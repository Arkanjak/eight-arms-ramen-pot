#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot - a square illustration rendered with stdlib only.

An octopus chef in a hachimaki runs the whole ramen counter at once:
ringing the bell, wiping sweat, lifting noodles, sprinkling green
onions, stirring the stock pot, holding a bowl, pouring broth, and
serving a very patient cat customer.
"""
import math, os, struct, zlib

W = H = 1024
img = bytearray(W * H * 3)

def blend(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            img[i], img[i+1], img[i+2] = c
        else:
            img[i]   = int(img[i]   * (1-a) + c[0] * a)
            img[i+1] = int(img[i+1] * (1-a) + c[1] * a)
            img[i+2] = int(img[i+2] * (1-a) + c[2] * a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        for x in range(max(0,int(x0)), min(W,int(x1))):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(max(0,int(cy-ry)), min(H,int(cy+ry+1))):
        dy = (y-cy)/ry
        if abs(dy) > 1: continue
        dx = rx * math.sqrt(1-dy*dy)
        for x in range(max(0,int(cx-dx)), min(W,int(cx+dx+1))):
            blend(x, y, c, a)

def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)

def ring(cx, cy, r, wdt, c, a=1.0, a0=0, a1=360):
    steps = max(24, int(r * 2))
    for i in range(steps+1):
        t = math.radians(a0 + (a1-a0) * i / steps)
        circle(cx + r*math.cos(t), cy + r*math.sin(t), wdt/2, c, a)

def line(x0, y0, x1, y1, wdt, c, a=1.0):
    steps = max(2, int(math.hypot(x1-x0, y1-y0) * 1.5))
    for i in range(steps+1):
        t = i/steps
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, wdt/2, c, a)

def curve(pts, wdt, c, a=1.0):
    # Catmull-Rom through pts
    p = [pts[0]] + list(pts) + [pts[-1]]
    for s in range(len(p)-3):
        for i in range(28):
            t = i/28; t2, t3 = t*t, t*t*t
            x = 0.5*((2*p[s+1][0]) + (-p[s][0]+p[s+2][0])*t +
                     (2*p[s][0]-5*p[s+1][0]+4*p[s+2][0]-p[s+3][0])*t2 +
                     (-p[s][0]+3*p[s+1][0]-3*p[s+2][0]+p[s+3][0])*t3)
            y = 0.5*((2*p[s+1][1]) + (-p[s][1]+p[s+2][1])*t +
                     (2*p[s][1]-5*p[s+1][1]+4*p[s+2][1]-p[s+3][1])*t2 +
                     (-p[s][1]+3*p[s+1][1]-3*p[s+2][1]+p[s+3][1])*t3)
            circle(x, y, wdt/2, c, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys)+1))):
        nodes = []
        for i in range(len(pts)):
            x0,y0 = pts[i]; x1,y1 = pts[(i+1)%len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y-y0)/(y1-y0)*(x1-x0))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0,int(nodes[i])), min(W,int(nodes[i+1]+1))):
                blend(x, y, c, a)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0+r, y0, x1-r, y1, c, a); rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)):
        circle(cx, cy, r, c, a)

# ---------- palette ----------
INK=(43,26,32); WALL_T=(38,64,72); WALL_B=(96,52,44)
WOOD=(146,88,50); WOOD_D=(104,58,34); WOOD_L=(190,128,74)
OCTO=(238,110,92); OCTO_D=(196,72,66); OCTO_L=(255,160,138); SUCK=(255,214,196)
CREAM=(255,240,214); RED=(205,48,48); GOLD=(250,190,70)
BROTH=(244,176,84); NOODLE=(255,220,130); GREEN=(92,190,92)
TEAL=(36,128,128); NAVY=(34,52,96); WHITE=(255,252,246)

# ---------- background: warm kitchen ----------
for y in range(H):
    t = y/H
    c = tuple(int(WALL_T[i]*(1-t)+WALL_B[i]*t) for i in range(3))
    rect(0, y, W, y+1, c)
# wall planks
for x in range(64, W, 128):
    rect(x, 0, x+4, 800, (0,0,0), 0.14)
# noren curtain across the top
for i in range(5):
    x = 92 + i*172
    rrect(x, 18, x+150, 150, 10, (44,74,120))
    rect(x, 18, x+150, 42, (32,54,92))
    circle(x+75, 92, 30, CREAM, 0.92)
    ring(x+75, 92, 30, 5, RED, 0.9)
    curve([(x+58,92),(x+75,72),(x+92,92),(x+75,112),(x+58,92)], 6, RED, 0.85)
rect(60, 8, 964, 22, WOOD_D)
# lanterns with glow
for lx in (118, 906):
    for r, a in ((150,0.10),(110,0.12),(78,0.14)):
        circle(lx, 238, r, (255,190,90), a)
    line(lx, 150, lx, 182, 5, INK)
    ellipse(lx, 240, 52, 62, (255,166,66))
    ellipse(lx-14, 226, 30, 44, (255,205,110), 0.8)
    for dy in (-38,-14,12,38):
        ring(lx, 240+dy, 46-abs(dy)//3, 4, (214,110,44), 0.55, 15, 165)
    rect(lx-24, 176, lx+24, 190, INK); rect(lx-24, 292, lx+24, 306, INK)
    line(lx, 306, lx, 340, 4, RED); circle(lx, 348, 9, RED)
# shelf with jars, back right / left
rect(716, 372, 972, 388, WOOD_D)
for jx, jc in ((752,TEAL),(820,RED),(892,GOLD)):
    rrect(jx-26, 318, jx+26, 374, 9, jc); rect(jx-18, 306, jx+18, 320, WOOD_D)
    ellipse(jx-8, 338, 9, 18, WHITE, 0.28)
rect(52, 372, 250, 388, WOOD_D)
for jx, jc in ((96,GREEN),(162,GOLD),(222,TEAL)):
    rrect(jx-24, 322, jx+24, 374, 9, jc); rect(jx-16, 310, jx+16, 324, WOOD_D)

# ---------- counter ----------
rect(0, 800, W, H, WOOD)
rect(0, 800, W, 828, WOOD_L)
for y in (866, 928, 986):
    rect(0, y, W, y+5, WOOD_D, 0.55)
for x in range(40, W, 170):
    rect(x, 828, x+4, H, WOOD_D, 0.35)
ellipse(512, 1010, 470, 60, (0,0,0), 0.16)

def steam(cx, cy, s=1.0, a=0.75):
    for k, off in enumerate((-46, 0, 46)):
        pts = [(cx+off*s, cy), (cx+(off-26)*s, cy-52*s),
               (cx+(off+26)*s, cy-104*s), (cx+off*s, cy-156*s)]
        curve(pts, 15*s, WHITE, a*0.35)
        curve(pts, 7*s, WHITE, a)

def bowl(cx, cy, r, body=NAVY, detail=True):
    ellipse(cx, cy+r*0.62, r*0.72, r*0.16, (0,0,0), 0.22)      # shadow
    poly([(cx-r,cy),(cx+r,cy),(cx+r*0.55,cy+r*0.62),(cx-r*0.55,cy+r*0.62)], body)
    ellipse(cx, cy, r, r*0.30, body)
    ellipse(cx, cy, r*0.90, r*0.25, BROTH)
    ellipse(cx-r*0.3, cy-r*0.05, r*0.42, r*0.13, (255,205,120), 0.75)
    ring(cx, cy, r*0.97, 5, CREAM, 0.9, 8, 172)
    if detail:
        for k in range(5):  # noodle swirls
            ring(cx-r*0.45+k*r*0.22, cy+((k%2)*8-4), r*0.13, 5, NOODLE, 0.95, 0, 300)
        ellipse(cx+r*0.48, cy-r*0.06, r*0.20, r*0.15, WHITE)      # egg
        circle(cx+r*0.48, cy-r*0.06, r*0.10, (255,170,40))
        circle(cx-r*0.52, cy-r*0.10, r*0.16, WHITE)               # narutomaki
        ring(cx-r*0.52, cy-r*0.10, r*0.09, 5, (245,130,170), 1, 0, 320)
        rrect(cx+r*0.18, cy-r*0.52, cx+r*0.52, cy-r*0.05, 4, (30,70,52))  # nori
        for gx, gy in ((-0.1,-0.14),(0.05,0.08),(-0.28,0.06),(0.24,-0.16)):
            circle(cx+gx*r, cy+gy*r, 6, GREEN)

def tentacle(pts, wdt=44):
    curve(pts, wdt+10, OCTO_D)          # outline/shadow side
    curve([(x, y-5) for x, y in pts], wdt, OCTO)
    curve([(x-6, y-13) for x, y in pts], wdt*0.38, OCTO_L, 0.55)  # highlight
    # suckers along the last stretch
    for t in (0.55, 0.72, 0.88):
        i = min(len(pts)-2, int(t*(len(pts)-1))); f = t*(len(pts)-1)-i
        x = pts[i][0]+(pts[i+1][0]-pts[i][0])*f
        y = pts[i][1]+(pts[i+1][1]-pts[i][1])*f
        circle(x, y+8, 9, SUCK, 0.9); circle(x, y+8, 4.5, OCTO_D, 0.65)

# ---------- eight arms, eight jobs (behind head first) ----------
tentacle([(430,470),(300,380),(238,300),(252,232)])            # 1 ring the bell
tentacle([(600,460),(716,372),(742,292),(706,238)])            # 2 wipe sweat
tentacle([(392,560),(252,540),(168,470),(150,398)])            # 3 lift noodles
tentacle([(640,560),(790,520),(858,452),(884,392)])            # 4 sprinkle onions
tentacle([(380,650),(262,700),(212,780),(226,842)])            # 5 stir the pot
tentacle([(652,650),(780,690),(842,760),(828,830)])            # 6 hold a bowl
tentacle([(440,700),(380,790),(392,866),(452,892)])            # 7 pour broth
tentacle([(596,706),(676,800),(742,872),(812,892)])            # 8 serve the cat

# ---------- big stock pot (left) ----------
ellipse(228, 928, 150, 26, (0,0,0), 0.25)
rrect(96, 782, 360, 928, 26, (84,92,104))
rrect(96, 782, 360, 928, 26, (0,0,0), 0.0)
rect(112, 800, 150, 910, WHITE, 0.20)
ellipse(228, 784, 136, 34, (58,64,76))
ellipse(228, 782, 122, 28, BROTH)
ellipse(196, 776, 58, 14, (255,208,128), 0.8)
for bx, by, br in ((168,780,13),(238,790,17),(292,776,11),(206,792,9)):
    circle(bx, by, br, (255,226,160), 0.85)
ring(96, 838, 26, 12, (58,64,76), 1, 90, 270)
ring(360, 838, 26, 12, (58,64,76), 1, -90, 90)
steam(228, 742, 1.05, 0.8)
line(226, 842, 262, 716, 17, WOOD_D)                            # stirring paddle
ellipse(224, 852, 26, 17, WOOD_L)

# ---------- lifted noodles + small bowl (left) ----------
bowl(150, 512, 86, TEAL)
line(118, 398, 196, 330, 9, WOOD_D); line(150, 392, 228, 336, 9, WOOD_D)
for k in range(7):
    x = 122 + k*11
    curve([(x,392),(x-9,438),(x+9,478),(x,508)], 7, NOODLE)
ellipse(158, 392, 44, 17, NOODLE)

# ---------- bell (top left) ----------
line(252, 232, 252, 196, 6, INK)
poly([(214,268),(290,268),(272,206),(232,206)], GOLD)
ellipse(252, 268, 40, 11, (214,140,36))
circle(252, 284, 12, (214,140,36)); circle(252, 198, 10, RED)
for r in (58, 80):
    ring(252, 244, r, 6, GOLD, 0.75, -52, 52)
    ring(252, 244, r, 6, GOLD, 0.75, 128, 232)

# ---------- sweat towel (top right) ----------
rrect(688, 148, 824, 222, 16, CREAM)
for x in range(704, 818, 24):
    rect(x, 154, x+9, 216, TEAL, 0.75)
for sx, sy in ((664,268),(700,300),(646,318)):
    poly([(sx,sy-18),(sx+13,sy+10),(sx-13,sy+10)], (120,205,240))
    circle(sx, sy+10, 13, (120,205,240))
    circle(sx-4, sy+6, 4, WHITE, 0.9)

# ---------- sprinkle bowl (right) + green onion rain ----------
bowl(884, 560, 92, RED)
for k in range(16):
    gx = 826 + (k*37) % 118; gy = 420 + (k*53) % 108
    ring(gx, gy, 8, 5, GREEN, 0.95)
circle(884, 398, 17, GREEN); circle(884, 398, 9, (170,230,150))
steam(884, 516, 0.62, 0.55)

# ---------- held bowl (right, mid) ----------
bowl(792, 838, 98, NAVY)
steam(792, 794, 0.7, 0.6)

# ---------- ladle pouring broth (centre bottom) ----------
bowl(486, 958, 104, TEAL)
line(470, 918, 404, 806, 13, WOOD_D)
ellipse(476, 910, 34, 20, (120,128,142))
ellipse(476, 906, 27, 15, BROTH)
curve([(472,924),(470,944),(474,960)], 11, BROTH, 0.95)
curve([(486,922),(488,942),(486,958)], 6, (255,205,120), 0.9)
steam(420, 916, 0.55, 0.5)

# ---------- octopus chef: body, apron, head ----------
ellipse(516, 800, 196, 150, OCTO_D)
ellipse(512, 782, 192, 152, OCTO)
poly([(424,676),(600,676),(646,918),(378,918)], CREAM)          # apron
poly([(424,676),(600,676),(612,760),(412,760)], (255,248,232))
rect(378, 892, 646, 918, RED)
circle(512, 824, 34, RED); ring(512, 824, 34, 5, CREAM, 0.9)
curve([(496,824),(512,806),(528,824),(512,842),(496,824)], 6, CREAM)
line(452, 676, 486, 612, 15, CREAM); line(572, 676, 538, 612, 15, CREAM)
ellipse(512, 428, 198, 196, OCTO_D)                             # head shadow edge
ellipse(506, 418, 198, 198, OCTO)
ellipse(452, 330, 104, 78, OCTO_L, 0.55)                        # sheen
for sx, sy, sr in ((382,470,15),(648,452,18),(604,548,13),(420,556,12)):
    circle(sx, sy, sr, OCTO_D, 0.35)
# hachimaki headband + knot tails
poly([(322,352),(690,352),(682,262),(330,262)], WHITE)
poly([(322,352),(690,352),(688,322),(324,322)], (238,230,214))
circle(506, 306, 40, RED); circle(494, 292, 13, (240,110,100), 0.8)
poly([(678,282),(768,238),(742,322),(684,330)], WHITE)
poly([(684,330),(756,344),(700,402),(672,352)], (238,230,214))
# focused face: brows, eyes, cheeks, determined mouth
line(398, 408, 472, 430, 17, INK); line(614, 408, 540, 430, 17, INK)
for ex in (438, 574):
    ellipse(ex, 468, 37, 42, WHITE)
    circle(ex+8, 476, 20, INK); circle(ex+15, 468, 7, WHITE)
ellipse(378, 536, 40, 24, (255,140,130), 0.75)
ellipse(640, 536, 40, 24, (255,140,130), 0.75)
ring(506, 548, 34, 13, INK, 1, 18, 162)                          # gritted grin
for tx in (486, 506, 526):
    line(tx, 572, tx, 556, 5, WHITE)
ellipse(506, 516, 13, 9, OCTO_D, 0.6)                            # nose bump

# ---------- cat customer (bottom right) ----------
ellipse(906, 972, 96, 48, (0,0,0), 0.22)
ellipse(906, 902, 80, 74, (250,176,92))
poly([(848,856),(864,784),(906,836)], (250,176,92))
poly([(964,856),(948,784),(906,836)], (250,176,92))
poly([(859,842),(868,808),(890,836)], (255,170,180))
poly([(953,842),(944,808),(922,836)], (255,170,180))
for sx in (880, 906, 932):
    line(sx, 838, sx, 862, 9, (214,128,52))
for ex in (876, 936):
    ellipse(ex, 898, 14, 19, INK); circle(ex+5, 890, 5, WHITE)
poly([(898,920),(914,920),(906,932)], (235,110,130))
ring(906, 930, 16, 6, INK, 1, 15, 165)
for wy in (914, 930):
    line(828, wy, 870, wy+4, 4, INK, 0.7); line(984, wy, 942, wy+4, 4, INK, 0.7)
ellipse(906, 968, 66, 36, (255,214,170))
# served mini bowl in front of the cat
bowl(812, 968, 62, RED)

# order tickets fluttering on a rail: business is booming
line(330, 178, 700, 178, 5, INK, 0.65)
for i, tx in enumerate((372, 452, 532, 612)):
    tilt = 10 if i % 2 else -8
    poly([(tx,180),(tx+56,180+tilt),(tx+56,246+tilt),(tx,246)], CREAM)
    circle(tx+28, 188+tilt//2, 6, RED)
    for ly in (206, 222):
        line(tx+10, ly+tilt//2, tx+46, ly+tilt//2, 5, (150,120,100), 0.8)
# motion arcs around the busiest arms + sparkles in the lantern light
for r in (66, 92):
    ring(226, 800, r, 6, WHITE, 0.35, 200, 300)
    ring(884, 470, r-14, 6, GOLD, 0.4, -30, 70)
for sx, sy in ((300,560),(724,612),(512,196),(150,640),(880,720)):
    line(sx-16, sy, sx+16, sy, 6, (255,232,160), 0.9)
    line(sx, sy-16, sx, sy+16, 6, (255,232,160), 0.9)
    circle(sx, sy, 6, WHITE)

# warm vignette
for y in range(H):
    for x in (0, W-1):
        pass
for r, a in ((800,0.05),(760,0.05)):
    ring(512, 512, r, 60, (20,8,8), a)

def write_png(path):
    raw = b"".join(b"\x00" + bytes(img[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))
    print("wrote", os.path.join(out, "entry.png"))
