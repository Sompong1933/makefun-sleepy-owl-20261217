#!/usr/bin/env python3
"""Brewed to Perfection — a sleepy owl barista's first latte art.

Pure standard library: hand-rasterised scanline shapes, 2x supersampling,
written as a square 1024x1024 PNG. One frozen moment: one eye half-shut,
feathers ruffled, and the milk heart landing hilariously crooked.
"""
import math, os, struct, sys, zlib

S = 2
W = H = 1024 * S

def C(h):
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)
    def span(self, y, x0, x1, col, a=1.0):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(round(x0))); x1 = min(W - 1, int(round(x1)))
        if x1 < x0:
            return
        row = y * W * 3
        if a >= 1.0:
            self.px[row+x0*3:row+(x1+1)*3] = bytes(col) * (x1 - x0 + 1)
        else:
            ia = 1.0 - a
            for x in range(x0, x1 + 1):
                i = row + x * 3
                self.px[i] = int(self.px[i]*ia + col[0]*a)
                self.px[i+1] = int(self.px[i+1]*ia + col[1]*a)
                self.px[i+2] = int(self.px[i+2]*ia + col[2]*a)
    def rect(self, x, y, w, h, col, a=1.0):
        for yy in range(int(y*S), int((y+h)*S)):
            self.span(yy, x*S, (x+w)*S - 1, col, a)
    def vgrad(self, x, y, w, h, top, bot):
        for i in range(int(h*S)):
            t = i / max(1, h*S - 1)
            col = tuple(int(top[k] + (bot[k]-top[k])*t) for k in range(3))
            self.span(int(y*S)+i, x*S, (x+w)*S - 1, col)
    def ellipse(self, cx, cy, rx, ry, col, a=1.0):
        for yy in range(int((cy-ry)*S), int((cy+ry)*S)+1):
            t = (yy/S - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t*t)
            self.span(yy, (cx-dx)*S, (cx+dx)*S, col, a)
    def rrect(self, x, y, w, h, r, col, a=1.0):
        r = min(r, w/2, h/2)
        for yy in range(int(y*S), int((y+h)*S)):
            py = yy / S
            if py < y + r:
                dy = (y + r) - py; inset = r - math.sqrt(max(0.0, r*r - dy*dy))
            elif py > y + h - r:
                dy = py - (y + h - r); inset = r - math.sqrt(max(0.0, r*r - dy*dy))
            else:
                inset = 0
            self.span(yy, (x+inset)*S, (x+w-inset)*S, col, a)
    def poly(self, pts, col, a=1.0):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
            py = yy / S; xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                self.span(yy, xs[i]*S, xs[i+1]*S, col, a)
    def line(self, x1, y1, x2, y2, w, col, a=1.0):
        n = max(2, int(math.hypot(x2-x1, y2-y1) * 2))
        for i in range(n + 1):
            t = i / n
            self.ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, col, a)
    def curve(self, pts, w, col, a=1.0):
        for i in range(len(pts)-1):
            self.line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], w, col, a)
    def ring(self, cx, cy, r, w, col, a=1.0, a0=0.0, a1=6.2832):
        n = max(8, int(abs(a1-a0) * r))
        for i in range(n + 1):
            t = a0 + (a1-a0) * i / n
            self.ellipse(cx+r*math.cos(t), cy+r*math.sin(t), w/2, w/2, col, a)

def heart(cv, cx, cy, s, col, a=1.0, tilt=0.0):
    # tilt shifts the point sideways: the crooked latte heart
    cv.ellipse(cx-s*0.45, cy-s*0.25, s*0.5, s*0.5, col, a)
    cv.ellipse(cx+s*0.45, cy-s*0.25, s*0.5, s*0.5, col, a)
    cv.poly([(cx-s*0.92, cy-s*0.05), (cx+s*0.92, cy-s*0.05), (cx+tilt, cy+s)], col, a)

def draw():
    cv = Canvas()
    # cozy cafe wall, dawn light
    cv.vgrad(0, 0, 1024, 1024, C("f3ddba"), C("e8c491"))
    # arched window, sunrise (right)
    cv.rrect(724, 64, 240, 340, 110, C("7a4a2b"))
    cv.rrect(742, 82, 204, 304, 96, C("f9c784"))
    cv.ellipse(844, 330, 74, 74, C("ffdf8e"))
    cv.ellipse(844, 330, 100, 100, C("ffe9b0"), 0.45)
    cv.poly([(760, 386), (824, 306), (880, 352), (928, 320), (928, 386)], C("c97e5a"), 0.8)
    cv.rect(838, 82, 10, 304, C("7a4a2b"))
    # menu board (left) with chalk lines + cup doodle
    cv.rrect(52, 70, 252, 300, 18, C("6b4226"))
    cv.rrect(68, 86, 220, 268, 12, C("33524a"))
    cv.rrect(104, 116, 148, 16, 8, C("f7ead2"), 0.95)
    for i, lw in enumerate([168, 132, 156, 104]):
        cv.rrect(92, 164+i*38, lw, 11, 5, C("f7ead2"), 0.75)
    cv.rrect(140, 300, 58, 34, 8, C("f7ead2"), 0.9)
    cv.ring(208, 317, 15, 7, C("f7ead2"), 0.9, -1.2, 1.2)
    cv.curve([(156, 288), (150, 272), (162, 258)], 6, C("f7ead2"), 0.8)
    cv.curve([(182, 288), (176, 272), (188, 258)], 6, C("f7ead2"), 0.8)
    # string lights
    pts = [(40+ i*118, 36 + int(20*math.sin(i*1.1))) for i in range(9)]
    cv.curve(pts, 5, C("6b4226"), 0.8)
    for i, (lx, ly) in enumerate(pts):
        if i % 2 == 0:
            cv.ellipse(lx, ly+22, 15, 19, C("ffd94d")); cv.ellipse(lx, ly+22, 26, 30, C("ffe9a8"), 0.4)
    # counter
    cv.vgrad(0, 800, 1024, 224, C("9c6642"), C("71462a"))
    cv.rect(0, 800, 1024, 16, C("c98d5f"))
    for gy in (872, 942):
        cv.rect(0, gy, 1024, 4, C("5b3a22"), 0.5)
    cv.ellipse(560, 846, 330, 38, C("4a2e18"), 0.35)

    # ---- mug with crooked heart (the payoff, front right) ----
    cv.ellipse(700, 828, 150, 26, C("e8dcc4"))            # saucer
    cv.ellipse(700, 820, 150, 26, C("fff6e8"))
    cv.rrect(596, 668, 208, 150, 34, C("c94f4f"))          # mug body
    cv.rrect(596, 668, 208, 150, 34, C("e2725b"), 0.35)
    cv.ring(826, 742, 52, 26, C("c94f4f"), 1.0, -1.35, 1.35)  # handle
    cv.ellipse(700, 674, 104, 30, C("6f4423"))             # coffee surface
    cv.ellipse(700, 670, 104, 30, C("8a5a30"))
    heart(cv, 726, 658, 30, C("fff3d6"), 1.0, tilt=28)     # hilariously crooked
    cv.ellipse(756, 686, 18, 8, C("fff3d6"), 0.85)        # stray milk blob
    cv.ellipse(632, 690, 12, 6, C("fff3d6"), 0.7)
    # steam curls
    cv.curve([(640, 622), (626, 588), (644, 556)], 10, C("ffffff"), 0.65)
    cv.curve([(772, 616), (762, 586), (774, 558)], 9, C("ffffff"), 0.45)

    # ---- sleepy owl barista (center left) ----
    # tail + feet
    cv.poly([(330, 760), (420, 760), (448, 838), (302, 838)], C("7a5230"))
    cv.ellipse(352, 846, 40, 15, C("e9a13b")); cv.ellipse(432, 846, 40, 15, C("e9a13b"))
    # body
    cv.ellipse(392, 620, 158, 196, C("8a5f36"))
    cv.ellipse(392, 648, 122, 158, C("a97a48"))
    cv.ellipse(392, 690, 92, 116, C("f0dcbc"))             # belly
    for row in range(4):                                    # belly scallops
        for k in range(3):
            cv.ring(348+k*44+(row % 2)*20, 636+row*40, 17, 6, C("d9bd8f"), 0.9, 0.15, 3.0)
    # apron
    cv.poly([(322, 580), (462, 580), (486, 796), (298, 796)], C("4f7d6a"))
    cv.poly([(322, 580), (462, 580), (468, 636), (316, 636)], C("3f6857"))
    heart(cv, 392, 700, 26, C("ffd94d"))
    cv.rrect(352, 740, 80, 38, 10, C("3f6857"))
    cv.line(404, 746, 420, 712, 8, C("9aa5b1"))             # spoon in the pocket
    cv.ellipse(424, 704, 11, 15, C("c7d0d9"))
    cv.line(322, 580, 344, 520, 11, C("4f7d6a")); cv.line(462, 580, 440, 520, 11, C("4f7d6a"))
    # left wing resting, right wing pouring (drawn to jug below)
    cv.ellipse(252, 646, 52, 118, C("7a5230"))
    cv.ellipse(252, 646, 36, 96, C("8a5f36"))
    for fy in (700, 736, 772):
        cv.curve([(222, fy), (252, fy+16), (282, fy)], 7, C("6b4423"), 0.7)
    # head
    cv.ellipse(392, 420, 150, 132, C("8a5f36"))
    cv.ellipse(392, 404, 150, 118, C("a97a48"))
    # ruffled ear tufts, one flopped
    cv.poly([(272, 344), (300, 252), (344, 330)], C("7a5230"))
    cv.poly([(512, 344), (556, 282), (560, 356), (470, 332)], C("7a5230"))
    cv.poly([(300, 330), (316, 276), (340, 326)], C("a97a48"))
    # face discs
    cv.ellipse(338, 420, 66, 72, C("f0dcbc")); cv.ellipse(446, 420, 66, 72, C("f0dcbc"))
    # wide eye (left) staring at the pour
    cv.ellipse(338, 424, 40, 44, C("ffffff"))
    cv.ellipse(352, 432, 21, 24, C("2b2118")); cv.ellipse(359, 422, 8, 10, C("ffffff"))
    # half-shut sleepy eye (right)
    cv.ellipse(446, 424, 40, 44, C("ffffff"))
    cv.ellipse(458, 438, 19, 20, C("2b2118")); cv.ellipse(464, 430, 7, 8, C("ffffff"))
    cv.ellipse(446, 398, 44, 34, C("a97a48"))               # heavy rounded lid
    cv.ellipse(446, 388, 40, 26, C("b98a56"))
    cv.curve([(406, 440), (446, 428), (486, 432)], 9, C("7a5230"))
    for lx in (420, 446, 472):                              # lashes on lid
        cv.line(lx, 436, lx-4, 452, 6, C("5b3a22"))
    # droopy brow + beak, tiny yawn
    cv.curve([(296, 372), (338, 358), (380, 370)], 10, C("7a5230"))
    cv.poly([(372, 470), (412, 470), (392, 502)], C("e9a13b"))
    cv.ellipse(392, 506, 13, 16, C("8a4a3a")); cv.ellipse(392, 514, 9, 8, C("e2725b"))
    # rosy cheeks + stray ruffled feathers
    cv.ellipse(292, 486, 24, 15, C("f0a58a"), 0.85); cv.ellipse(492, 486, 24, 15, C("f0a58a"), 0.85)
    for fx, fy, ang in [(262, 420, -0.6), (524, 440, 0.7), (392, 292, 0.1), (300, 540, -0.4)]:
        cv.line(fx, fy, fx+int(34*math.sin(ang)), fy-30, 9, C("c99a5e"))
    # Zzz drifting up
    for zx, zy, zs in [(560, 300, 17), (606, 248, 24), (664, 186, 33)]:
        cv.line(zx-zs, zy-zs, zx+zs, zy-zs, 9, C("7a9cc6"))
        cv.line(zx+zs, zy-zs, zx-zs, zy+zs, 9, C("7a9cc6"))
        cv.line(zx-zs, zy+zs, zx+zs, zy+zs, 9, C("7a9cc6"))

    # pouring wing + milk jug, tilted over the mug
    cv.line(500, 610, 592, 540, 62, C("7a5230"))
    cv.line(500, 610, 592, 540, 44, C("8a5f36"))
    cv.poly([(566, 470), (664, 512), (640, 612), (548, 578)], C("c7d0d9"))   # jug
    cv.poly([(566, 470), (664, 512), (654, 556), (560, 524)], C("e6edf2"))
    cv.ellipse(616, 490, 52, 20, C("ffffff"))               # milk surface
    cv.poly([(664, 512), (700, 536), (660, 552)], C("c7d0d9"))  # spout
    cv.ring(552, 522, 34, 15, C("9aa5b1"), 1.0, 1.4, 4.6)   # jug handle
    cv.ellipse(592, 548, 30, 34, C("7a5230"))               # wing tip gripping
    # the milk stream, wobbling into the mug
    cv.curve([(692, 542), (686, 584), (696, 620), (690, 652)], 13, C("fff6e8"))
    cv.ellipse(690, 656, 12, 9, C("fff6e8"))
    cv.ellipse(716, 600, 7, 9, C("fff6e8"), 0.9)           # stray droplet

    # croissant plate + coffee beans on counter
    cv.ellipse(150, 852, 104, 24, C("fff6e8")); cv.ellipse(150, 846, 104, 24, C("e8dcc4"))
    cv.ellipse(150, 818, 62, 34, C("d18a3d"))
    cv.ellipse(102, 828, 30, 24, C("c97e35")); cv.ellipse(198, 828, 30, 24, C("c97e35"))
    for cx in (124, 150, 176):
        cv.curve([(cx, 792), (cx-6, 818), (cx, 842)], 7, C("a55f26"), 0.7)
    for bx, by in [(900, 896), (946, 918), (862, 928), (300, 920)]:
        cv.ellipse(bx, by, 17, 23, C("6f4423"))
        cv.curve([(bx, by-20), (bx-7, by), (bx, by+20)], 5, C("4a2e18"))
    # sparkles
    for sx, sy in [(700, 452), (196, 470), (902, 520)]:
        cv.line(sx-15, sy, sx+15, sy, 7, C("ffd94d")); cv.line(sx, sy-15, sx, sy+15, 7, C("ffd94d"))
    return cv

def downsample(cv):
    w = h = 1024
    out = bytearray(w * h * 3); src = cv.px
    for y in range(h):
        r0 = (2*y) * W * 3; r1 = (2*y+1) * W * 3; orow = y * w * 3
        for x in range(w):
            i0 = r0 + 6*x; i1 = r1 + 6*x; o = orow + 3*x
            out[o] = (src[i0]+src[i0+3]+src[i1]+src[i1+3]) >> 2
            out[o+1] = (src[i0+1]+src[i0+4]+src[i1+1]+src[i1+4]) >> 2
            out[o+2] = (src[i0+2]+src[i0+5]+src[i1+2]+src[i1+5]) >> 2
    return w, h, out

def write_png(path, w, h, rgb):
    raw = bytearray(); stride = w * 3
    for y in range(h):
        raw.append(0); raw += rgb[y*stride:(y+1)*stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    w, h, rgb = downsample(draw())
    assert (w, h) == (1024, 1024)
    n = write_png(os.path.join(out_dir, "entry.png"), w, h, rgb)
    print(f"wrote {os.path.join(out_dir, 'entry.png')} {w}x{h} {n} bytes")
    return 0

if __name__ == "__main__":
    sys.exit(main())
