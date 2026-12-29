"""記事のヒーロー画像（イラスト）のもと。

    python3 tools/heroes/draw.py            すべて作り直す
    python3 tools/heroes/draw.py 238 241    指定した記事だけ

SVG をここで組み立て、Chrome ヘッドレスで 1600x900 に撮って
public/images/posts/hero-<wpId>.png に置く。続けて `npm run images` で WebP を作る。
"""
import math, pathlib, subprocess, sys, tempfile

SITE = pathlib.Path(__file__).resolve().parents[2]
OUT = SITE / "public/images/posts"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INK = "#26314f"
RED, DRED, WHITE, GOLD = "#d9483b", "#b8372c", "#ffffff", "#e9b44c"


def g(body, x=0, y=0, r=0, s=1):
    return f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{body}</g>'

def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'

def circ(x, y, r, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'

def ell(x, y, rx, ry, fill, extra=""):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" {extra}/>'

def path(d, fill="none", stroke="none", w=0, extra=""):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')

def shadow(x, y, rx, ry=22, o=.16):
    return ell(x, y, rx, ry, INK, f'opacity="{o}"')

SH = 'filter="url(#sh)"'


def bow(s=1.0, right=RED, left=WHITE):
    """水引の蝶結び（紅白）。中心が原点"""
    o = ""
    for side, col in ((-1, left), (1, right)):
        edge = "#b5ad9d" if col == WHITE else DRED
        for k in (1, .8, .6):
            loop = (f"M0 0 C{side*70*k} {-120*k} {side*215*k} {-105*k} {side*200*k} {-20*k} "
                    f"C{side*190*k} {55*k} {side*70*k} {40*k} 0 0")
            o += path(loop, stroke=edge, w=15) + path(loop, stroke=col, w=11)
        for k in (0, 1, 2):
            tail = f"M0 0 C{side*(30+k*10)} 50 {side*(70+k*16)} 90 {side*(100+k*24)} {150-k*14}"
            o += path(tail, stroke=edge, w=15) + path(tail, stroke=col, w=11)
    o += rect(-20, -24, 40, 48, right, 12) + rect(-20, -24, 20, 48, "#f6efe4", 10)
    return g(o, s=s)

def noshi(s=1.0):
    """右上に付く、のし飾り"""
    return g(path("M0 -52 L26 -18 L18 58 L-18 58 L-26 -18 Z", RED)
             + path("M0 -52 L26 -18 L4 58 L-4 58 L-26 -18 Z", "#fbeae4")
             + rect(-5, -26, 10, 78, GOLD, 4), s=s)

def beer(s=1.0):
    o = path("M118 -70 h38 a44 44 0 0 1 44 44 v72 a44 44 0 0 1 -44 44 h-38", stroke="#fff3da", w=28)
    o += rect(-120, -130, 240, 290, "#fff3da", 30) + rect(-98, -60, 196, 200, "#f5a623", 18)
    for x in (-52, 0, 52):
        o += rect(x-11, -30, 22, 140, "#ffc65c", 11)
    for x, y, r in ((-92,-122,48), (-30,-146,58), (44,-138,54), (98,-116,42)):
        o += circ(x, y, r, WHITE)
    o += rect(-126, -126, 252, 66, WHITE, 32) + circ(-84, -46, 22, WHITE)
    return g(o, s=s)

def coin(x, y, r=46, hole=False):
    o = circ(0, 6, r, "#c98f22") + circ(0, 0, r, "#f3c04f") + circ(0, 0, r*.76, "none", 'stroke="#d9a033" stroke-width="5"')
    o += (circ(0, 0, r*.24, "#8b6a2a") if hole else
          path(f"M{-r*.32} {-r*.4} L0 0 L{r*.32} {-r*.4} M0 0 V{r*.46} M{-r*.3} {r*.08} H{r*.3} M{-r*.3} {r*.28} H{r*.3}", stroke="#a87414", w=6))
    return g(o, x, y)

def plum(x, y, r=30, col="#e8647c", core="#f7d774"):
    o = "".join(circ(r*.78*math.sin(a), -r*.78*math.cos(a), r*.58, col) for a in [i*2*math.pi/5 for i in range(5)])
    o += circ(0, 0, r*.5, col) + circ(0, 0, r*.27, core)
    return g(o, x, y)

def sakura(x, y, r=40, col="#f7a8bb", rot=0):
    p = path(f"M0 0 C{-r*.75} {-r*.4} {-r*.55} {-r*1.1} {-r*.14} {-r*1.12} L0 {-r*.95} L{r*.14} {-r*1.12} C{r*.55} {-r*1.1} {r*.75} {-r*.4} 0 0", col)
    return g("".join(g(p, r=i*72) for i in range(5)) + circ(0, 0, r*.2, "#d9587a"), x, y, rot)

def person(x, y, col, s=1.0):
    return g(circ(0, -34, 24, "#ffdfc4") + path("M-24 -38 a24 24 0 0 1 48 0 q-24 -16 -48 0", INK)
             + path("M-38 40 v-12 a38 34 0 0 1 76 0 v12 z", col), x, y, s=s)

def snow(pts, col=WHITE, o=.85):
    return "".join(circ(x, y, r, col, f'opacity="{o}"') for x, y, r in pts)


def a236():
    """忘年会の幹事：チェックリストとビール"""
    o = rect(0, 0, 1600, 900, "#fbe3bf") + circ(800, 430, 390, "#fdf1da") + rect(0, 740, 1600, 160, "#c9834a") + rect(0, 740, 1600, 16, "#dd9a5f")
    for x in range(100, 1600, 280):
        o += path(f"M{x} 0 v44", stroke="#8a4b2a", w=6) + ell(x, 104, 62, 68, "#e2573f") + rect(x-34, 34, 68, 16, INK, 6) + rect(x-34, 160, 68, 16, INK, 6)
        o += "".join(path(f"M{x-54} {y} q54 12 108 0", stroke="#c5432e", w=4) for y in (80, 104, 128))
    b = rect(-200, -270, 400, 560, "#8a5a3b", 28) + rect(-172, -226, 344, 488, WHITE, 12)
    b += rect(-84, -300, 168, 66, "#6f7891", 18) + circ(0, -296, 24, "#6f7891") + circ(0, -296, 10, "#fbe3bf")
    for i, w in enumerate((190, 150, 205, 130, 170)):
        y = -170 + i*84
        on = i < 4
        b += rect(-144, y, 50, 50, "#3aa76d" if on else WHITE, 12, 'stroke="%s" stroke-width="5"' % ("#3aa76d" if on else "#b9c0d0"))
        if on: b += path(f"M-132 {y+26} l11 12 l20 -25", stroke=WHITE, w=8)
        b += rect(-72, y+14, w, 22, "#c9d0de" if on else "#e3e7ef", 11)
    o += shadow(800, 806, 230) + g(b, 800, 520, -3)
    o += shadow(425, 806, 150) + g(beer(1.08), 400, 634) + shadow(1185, 806, 150) + g(beer(1.08), 1165, 634)
    return o

def a237():
    """一次会 → 二次会 → 締め。人が減っていく"""
    o = rect(0, 0, 1600, 900, "#232c52") + circ(1390, 150, 72, "#fbe6a8") + circ(1360, 132, 66, "#232c52")
    o += snow([(120,120,4),(300,70,5),(520,150,4),(760,70,5),(980,140,4),(1180,80,5),(220,250,3),(1500,300,4),(90,360,4)], "#fbe6a8", .8)
    for x, h, w in ((0,300,190),(200,220,150),(360,340,170),(560,250,180),(760,310,150),(930,230,190),(1140,330,170),(1330,240,140),(1480,310,130)):
        o += rect(x, 720-h, w, h, "#2f3a69")
        o += "".join(rect(x+22+i*42, 745-h+j*52, 20, 26, "#f2c766" if (i*3+j*5+x//10) % 4 == 0 else "#3e4a7e", 3) for i in range((w-30)//42) for j in range(3))
    o += rect(0, 720, 1600, 180, "#1a2142")
    o += path("M430 400 H640 M960 400 H1170", stroke="#f2c766", w=10, extra='stroke-dasharray="2 26"')
    for cx, col in ((280, "#f5a623"), (800, "#e8647c"), (1320, "#4fb3a5")):
        o += circ(cx, 400, 190, col) + circ(cx, 400, 164, "#f6dfb6")
    o += g(beer(.72), 268, 414)
    m = rect(-24, 0, 48, 176, INK, 20) + rect(-30, -18, 60, 40, "#e8647c", 10) + circ(0, -70, 66, "#aab3c8")
    m += "".join(path(f"M{-56+i*28} -104 q14 34 0 68", stroke="#8791ab", w=5) for i in range(5)) + rect(-66, -78, 132, 16, "#6f7891", 8)
    o += g(m, 778, 392, 28)
    o += path("M876 330 v-62 l44 -12 v58", stroke=INK, w=9) + ell(864, 332, 16, 12, INK) + ell(908, 318, 16, 12, INK)
    r = path("M-128 0 H128 C122 84 66 120 0 120 C-66 120 -122 84 -128 0Z", RED) + rect(-46, 112, 92, 22, DRED, 8)
    r += ell(0, 0, 128, 34, "#f1d9a6") + ell(0, 2, 112, 26, "#e0913a")
    r += "".join(path(f"M{-88+i*26} 4 q14 -16 28 0 t28 0", stroke="#fbe6a8", w=7) for i in range(5))
    r += ell(-42, -6, 32, 14, WHITE) + ell(-42, -6, 14, 8, "#f5a623") + rect(26, -44, 44, 50, "#2d4a3a", 4) + path("M40 -10 L150 -120 M62 -4 L172 -104", stroke="#8a5a3b", w=9)
    r += path("M-60 -50 q-16 -22 0 -44 t0 -44 M0 -56 q-16 -22 0 -44 t0 -40", stroke="#cfd5e2", w=8)
    o += g(r, 1312, 408, s=.95)
    cols = ["#f5a623", "#4fb3a5", "#e8647c", "#6d8be0", "#b57bd6", "#8bbf5a", "#ef8a4a", "#9aa5bf"]
    for cx, n in ((280, 8), (800, 6), (1320, 4)):
        o += "".join(person(cx + (i-(n-1)/2)*62, 756, cols[i], .78) for i in range(n))
    return o

def a238():
    """年末年始の旅行・帰省：初日の出の富士と、荷物を積んだ車"""
    o = '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fc3ea"/><stop offset=".55" stop-color="#fbe0c0"/><stop offset="1" stop-color="#fbb98a"/></linearGradient></defs>'
    o += rect(0, 0, 1600, 900, "url(#sky)") + circ(1150, 330, 210, "#fff1d6", 'opacity=".6"') + circ(1150, 330, 130, "#ef6a4a")
    o += path("M150 640 L560 190 Q620 150 680 190 L1090 640Z", "#5d78ab")
    o += path("M420 344 L560 190 Q620 150 680 190 L820 344 L762 318 L716 366 L660 318 L612 372 L556 320 L500 366 L470 322Z", WHITE)
    o += path("M0 640 Q240 520 520 610 T1060 590 T1600 560 V900 H0Z", "#7fae86") + path("M0 700 Q400 620 860 680 T1600 640 V900 H0Z", "#5f9670")
    o += rect(0, 726, 1600, 174, "#5a6278") + "".join(rect(x, 830, 110, 12, "#f4f1e6", 6) for x in range(30, 1600, 210)) + rect(0, 726, 1600, 10, "#e9ecf3")
    for x, y, s in ((190,170,1),(880,120,.8),(1430,150,.9)):
        o += g(rect(-90, -20, 180, 44, WHITE, 22) + circ(-30, -24, 40, WHITE) + circ(30, -18, 30, WHITE), x, y, s=s).replace("<g ", '<g opacity=".9" ', 1)
    c = rect(-170, -232, 150, 84, "#c5613f", 12) + rect(-116, -250, 44, 24, "none", 8, f'stroke="{INK}" stroke-width="8"') + rect(-150, -232, 10, 84, "#e9b44c") + rect(-50, -232, 10, 84, "#e9b44c")
    c += rect(-8, -214, 130, 66, "#4fb3a5", 12) + rect(48, -214, 14, 66, "#2f8478") + rect(-190, -150, 340, 14, INK, 7)
    c += path("M-330 60 V-10 Q-326 -40 -280 -46 L-226 -52 L-176 -120 Q-164 -138 -136 -138 H92 Q122 -138 140 -118 L200 -52 L292 -36 Q334 -28 336 14 V60 Q336 76 318 76 H-312 Q-330 76 -330 60Z", "#f7f4ec")
    c += path("M-196 -54 L-152 -108 Q-146 -116 -134 -116 H-34 V-54Z M-10 -54 V-116 H86 Q102 -116 112 -104 L156 -54Z", "#9fc6e4")
    c += "".join(circ(x, -72, 22, "#ffdfc4") + path(f"M{x-23} -76 a23 23 0 0 1 46 0 q-22 -14 -46 0", INK) + rect(x-26, -58, 52, 6, col) for x, col in ((-104,"#e8647c"),(34,"#6d8be0"),(98,"#f5a623")))
    c += rect(-330, 14, 666, 14, "#ef8a4a") + rect(296, -20, 38, 24, "#ffd36b", 8) + rect(-330, -14, 22, 26, RED, 6) + rect(-90, -34, 40, 9, "#b9c0d0", 4) + rect(20, -34, 40, 9, "#b9c0d0", 4)
    for x in (-200, 204):
        c += circ(x, 76, 62, "#f7f4ec") + circ(x, 78, 54, INK) + circ(x, 78, 26, "#c9d0de")
    o += shadow(760, 800, 380, 20, .25) + g(c, 760, 664, s=1.08)
    return o

def a239():
    """お歳暮のお礼：のしの付いた箱と、お礼状"""
    o = rect(0, 0, 1600, 900, "#dfe8dc") + circ(760, 420, 400, "#edf3ea") + rect(0, 730, 1600, 170, "#b78a62") + rect(0, 730, 1600, 14, "#cda27b")
    o += snow([(140,140,10),(330,250,7),(210,430,9),(1290,120,10),(1470,250,8),(1380,420,9),(620,80,8),(980,100,7),(80,600,7),(1540,560,7)])
    b = rect(-330, -210, 660, 420, "#2f6b57", 14)
    b += "".join(circ(-290+i*76, -170+j*76+(i % 2)*38, 9, "#4b8a74") for i in range(9) for j in range(5) if -170+j*76+(i % 2)*38 < 200)
    b += rect(-215, -210, 430, 420, "#fffdf8") + rect(-215, -210, 430, 420, "none", 0, 'stroke="#e3ddd0" stroke-width="3"') + g(noshi(.8), 172, -148) + g(bow(.84), 0, 34)
    o += shadow(620, 772, 350) + g(b, 620, 558)
    l = g(rect(-170, -230, 340, 460, "#fffdf8", 8, SH) + "".join(rect(116-i*50, -188, 7, h, "#8c93a8", 3) for i, h in enumerate((300, 370, 340, 372, 210))) + plum(-120, 178, 30) + plum(-68, 200, 20, "#f4a3b1"), 1160, 500, 7)
    e = rect(-150, -96, 300, 192, "#f6e7cf", 8, SH) + path("M-150 -88 L0 26 L150 -88", stroke="#d9c39e", w=6) + circ(0, 22, 24, RED)
    o += shadow(1190, 776, 260) + l + g(e, 1330, 680, -6)
    return o

def a240():
    """喪中・寒中見舞い：静かな雪と、梅の枝のはがき。色はおさえる"""
    o = rect(0, 0, 1600, 900, "#d5dae5") + circ(800, 440, 410, "#e2e6ee")
    o += path("M0 760 Q420 670 860 744 T1600 716 V900 H0Z", "#eef1f6")
    o += snow([(130,130,9),(300,310,7),(210,560,9),(420,90,6),(1240,110,9),(1420,260,7),(1500,480,9),(1350,620,6),(700,70,6),(1000,60,8),(90,430,6),(1540,130,6)])
    back = rect(-190, -280, 380, 560, "#f3f1ec", 8, SH) + "".join(rect(-92+i*30, -240, 24, 32, "none", 3, 'stroke="#a7aec0" stroke-width="4"') for i in range(7)) + rect(-156, -244, 46, 56, "#b9c0d0", 4)
    back += "".join(rect(x, -150, 8, h, "#b1b8c8", 4) for x, h in ((96,280),(0,330),(-106,220)))
    f = rect(-200, -290, 400, 580, "#fbfaf7", 8, SH)
    f += path("M-200 210 C-120 170 -90 90 -30 40 C20 0 60 -60 90 -170 M-62 76 C-90 10 -96 -40 -90 -110 M10 6 C70 10 110 -10 150 -50", stroke="#6d6470", w=12)
    for x, y, r, c in ((-90,-118,34,"#fff"),(92,-176,36,"#fff"),(154,-56,30,"#fff"),(-28,38,32,"#fff"),(-126,150,28,"#fff"),(58,-66,26,"#fff")):
        f += plum(x, y, r+5, "#a9a2ba", "#a9a2ba") + plum(x, y, r, "#f1eef6", "#c9b98a")
    f += circ(-98, -34, 11, "#cfc9dc") + circ(98, 6, 11, "#cfc9dc") + circ(82, -120, 11, "#cfc9dc")
    f += "".join(rect(x, 110, 8, h, "#8c93a8", 4) for x, h in ((150,130),(112,150),(74,96)))
    o += shadow(810, 772, 430, 24, .12) + g(back, 1010, 455, 9) + g(f, 660, 455, -6)
    return o

def pochi(col, deco):
    return rect(-120, -190, 240, 380, col, 10, SH) + path("M-120 -180 Q-120 -190 -110 -190 H110 Q120 -190 120 -180 V-112 L0 -72 L-120 -112Z", "#00000014") + rect(-34, -60, 68, 190, "#fffaf0", 6) + deco

def a241():
    """お年玉：ポチ袋と硬貨、門松"""
    o = rect(0, 0, 1600, 900, "#f6c9b8") + circ(800, 450, 400, "#fbe0d2")
    o += "".join(path(f"M{x-r} {y} a{r} {r} 0 0 1 {2*r} 0 M{x-r*.66} {y} a{r*.66} {r*.66} 0 0 1 {1.32*r} 0 M{x-r*.33} {y} a{r*.33} {r*.33} 0 0 1 {.66*r} 0", stroke="#f0b39e", w=6) for x, y, r in ((130,180,90),(1480,200,90),(330,90,70),(1270,90,70)))
    o += rect(0, 740, 1600, 160, "#c8473a") + rect(0, 740, 1600, 14, "#dc6455")
    k = "".join(path(f"M{x-34} 60 V{-h} L{x+34} {-h-56} V60Z", c) + path(f"M{x-34} {-h} L{x+34} {-h-56} L{x+34} {-h-30} L{x-34} {-h+26}Z", "#e6f0c9") + rect(x-34, -h*.45, 68, 6, "#4b7f45") for x, h, c in ((-62,150,"#6fa45f"),(62,150,"#6fa45f"),(0,240,"#7fb56d")))
    k += "".join(path(f"M{x} 70 L{x+dx} {-10-abs(dx)*.2}", stroke="#2f6b4a", w=9) for x in (-80,80) for dx in (-60,-34,0,34,60))
    k += rect(-116, 50, 232, 120, "#d8b27a", 10) + "".join(rect(-116, y, 232, 9, "#a87a45") for y in (78, 128)) + plum(-60, 48, 26, "#e8647c") + plum(64, 44, 26, "#fff", "#f3c04f")
    for x in (190, 1410):
        o += shadow(x, 780, 150) + g(k, x, 606)
    dots = "".join(circ(x, y, 9, "#fbe6a8") for x, y in ((-84,-40),(-84,40),(-84,120),(84,-40),(84,40),(84,120)))
    o += g(pochi("#4f8fbf", "".join(path(f"M{x-22} {y} q22 -26 44 0", stroke="#dcebf6", w=6) for x in (-78, 78) for y in (0, 60, 120, 165)) + coin(0, 30, 22, True)), 520, 500, -11)
    o += g(pochi("#f3c04f", plum(-78, 20, 26) + plum(80, 120, 28) + plum(76, -30, 20, "#fff") + plum(-76, 130, 20, "#fff") + plum(0, 30, 20)), 1080, 500, 11)
    o += g(pochi(RED, dots + g(bow(.36), 0, 24)), 800, 478, 0, 1.14)
    for x, y, r, h in ((560,776,44,0),(650,800,50,1),(960,800,46,0),(1050,776,40,1),(806,812,50,0)):
        o += coin(x, y, r, h)
    return o

def a242():
    """成人祝い：蝶結びの祝儀袋と桜、18 と 20"""
    o = rect(0, 0, 1600, 900, "#fbdfe4") + circ(800, 440, 400, "#fdeef0") + path("M0 790 Q400 730 820 772 T1600 750 V900 H0Z", "#f5c3cd")
    fan = "".join(path(f"M0 0 L{430*math.sin(math.radians(a)):.1f} {-430*math.cos(math.radians(a)):.1f} L{430*math.sin(math.radians(a+12)):.1f} {-430*math.cos(math.radians(a+12)):.1f}Z", c) for a, c in zip(range(-66, 66, 12), ["#d9587a","#efc15a"]*6))
    o += g(fan, 330, 740, -20, .82) + g(fan, 1270, 740, 20, .82) + circ(330, 740, 20, INK) + circ(1270, 740, 20, INK)
    e = rect(-215, -310, 430, 620, "#fffdf8", 6, SH) + path("M-215 -310 H60 L-60 310 H-215Z", "#f7f2e8") + rect(-46, -290, 92, 580, "#fffdf8", 0, 'stroke="#e8e1d3" stroke-width="3"')
    e += g(noshi(1.05), 146, -218) + g(bow(1.02), 0, 20)
    o += shadow(800, 806, 260) + g(e, 800, 478, -3)
    for n, x, r in (("18", 390, -8), ("20", 1210, 8)):
        o += g(circ(0, 0, 104, WHITE, SH) + circ(0, 0, 88, "none", 'stroke="#d9587a" stroke-width="6"') + f'<text x="0" y="34" text-anchor="middle" font-family="Avenir Next, Helvetica, sans-serif" font-weight="700" font-size="96" fill="#b93a5e">{n}</text>', x, 560, r)
    for x, y, r, c in ((180,170,46,"#f7a8bb"),(420,110,34,"#f38ba4"),(1190,120,44,"#f7a8bb"),(1430,190,36,"#f38ba4"),(110,420,28,"#f7a8bb"),(1500,430,30,"#f7a8bb"),(560,220,24,"#f7a8bb"),(1050,250,24,"#f38ba4")):
        o += sakura(x, y, r, c, x % 60)
    return o

def a243():
    """実機レビュー：wa/ri の画面と虫めがね、感想のふきだし"""
    o = rect(0, 0, 1600, 900, "#dcdcf3") + circ(800, 450, 400, "#ebebfa")
    p = rect(-190, -370, 380, 740, INK, 56) + rect(-172, -352, 344, 704, "#f6f6fb", 42) + rect(-50, -338, 100, 24, INK, 12)
    p += rect(-140, -290, 150, 24, "#4a3986", 12) + "".join(circ(-112+i*66, -214, 26, c) for i, c in enumerate(("#f5a623", "#4fb3a5", "#e8647c", "#6d8be0")))
    p += path("M-146 -150 q0 -18 18 -18 h84 l22 24 h150 q18 0 18 18 v150 q0 18 -18 18 h-256 q-18 0 -18 -18z", "#ef8a2e") + circ(-92, -62, 30, "#ffd9ac") + rect(-44, -82, 150, 36, WHITE, 18) + rect(20, -20, 90, 16, "#ffd9ac", 8)
    for i, c in enumerate(("#e8647c", "#4fb3a5", "#6d8be0")):
        y = 86+i*78
        p += rect(-146, y, 292, 62, WHITE, 16) + circ(-112, y+31, 20, c) + rect(-78, y+22, 96, 18, "#c9d0de", 9) + rect(66, y+22, 62, 18, INK, 9)
    o += shadow(800, 836, 230) + g(p, 800, 450, -4)
    m = path("M96 96 L214 214", stroke="#4a3986", w=46) + circ(0, 0, 138, "#ffffff", 'opacity=".42"') + circ(0, 0, 138, "none", f'stroke="#4a3986" stroke-width="28"') + path("M-84 -34 a92 92 0 0 1 62 -56", stroke=WHITE, w=14)
    o += g(m, 960, 520)
    def bubble(w, h, tail, body):
        return path(f"M{-w/2+34} {-h/2} H{w/2-34} q34 0 34 34 V{h/2-34} q0 34 -34 34 H{-w/2+34} q-34 0 -34 -34 V{-h/2+34} q0 -34 34 -34Z M{tail*(w/2-90)-34} {h/2-4} L{tail*(w/2-20)} {h/2+62} L{tail*(w/2-90)+44} {h/2-4}Z", WHITE, extra=SH) + body
    ck = circ(-104, -26, 38, "#3aa76d") + path("M-122 -26 l13 14 l24 -30", stroke=WHITE, w=10) + rect(-46, -48, 170, 20, "#c9d0de", 10) + rect(-46, -12, 120, 20, "#c9d0de", 10) + rect(-140, 40, 264, 20, "#e3e7ef", 10)
    bulb = circ(-104, -22, 38, "#f3c04f") + rect(-119, 12, 30, 20, "#8c93a8", 6) + rect(-46, -48, 150, 20, "#c9d0de", 10) + rect(-46, -12, 176, 20, "#c9d0de", 10) + rect(-140, 50, 220, 20, "#e3e7ef", 10)
    o += g(bubble(350, 210, 1, ck), 350, 300, -3) + g(bubble(350, 210, -1, bulb), 1280, 250, 3)
    return o


ART = {n[1:]: f for n, f in list(globals().items()) if n[0] == "a" and n[1:].isdigit()}

def main():
    ids = sys.argv[1:] or sorted(ART)
    for i in ids:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">'
               '<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#26314f" flood-opacity=".2"/></filter></defs>'
               + ART[i]() + "</svg>")
        with tempfile.TemporaryDirectory() as t:
            h = pathlib.Path(t) / "a.html"
            h.write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0">{svg}', encoding="utf-8")
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/p",
                            "--window-size=1600,900", f"--screenshot={OUT}/hero-{i}.png", h.as_uri()],
                           check=True, capture_output=True, timeout=60)
        print(f"hero-{i}.png")

if __name__ == "__main__":
    main()
