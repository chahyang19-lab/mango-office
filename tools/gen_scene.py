"""Isometric office scene generator for 망고 비서실 (v2).

Room units: x -> lower right, y -> lower left, z -> up. Room is 12 x 12.
Run: python3 tools/gen_scene.py out.svg
"""

U = 21.5
OX = 300.0
OY = 148.0
VB = (30, 36, 540, 392)          # minX, minY, width, height of the viewBox
VIEWBOX = f"{VB[0]} {VB[1]} {VB[2]} {VB[3]}"
WALL_H = 4.7


def P(x, y, z=0.0):
    return (OX + (x - y) * U, OY + (x + y) * U * 0.5 - z * U)


def f(v):
    return f"{v:.1f}"


def pstr(points):
    return " ".join(f"{f(p[0])},{f(p[1])}" for p in points)


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def shade(color, amount):
    r, g, b = _hex(color)
    if amount >= 0:
        r, g, b = [int(v + (255 - v) * amount) for v in (r, g, b)]
    else:
        r, g, b = [int(v * (1 + amount)) for v in (r, g, b)]
    return "#%02X%02X%02X" % (r, g, b)


out = []


def poly(points, fill, opacity=None, stroke=None, sw=0.0, extra=""):
    a = f'<polygon points="{pstr(points)}" fill="{fill}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"'
    a += extra + "/>"
    out.append(a)


def line(p1, p2, color, sw=1.0, opacity=None, cap="round", dash=None):
    a = (f'<line x1="{f(p1[0])}" y1="{f(p1[1])}" x2="{f(p2[0])}" y2="{f(p2[1])}" '
         f'stroke="{color}" stroke-width="{sw}" stroke-linecap="{cap}"')
    if opacity is not None:
        a += f' opacity="{opacity}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    out.append(a + "/>")


def ellipse(cx, cy, rx, ry, fill, opacity=None, extra=""):
    a = f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    out.append(a + extra + "/>")


def rect_in_plane(axis, fixed, a0, a1, z0, z1, fill, opacity=None, stroke=None, sw=0.8, rx=None):
    if axis == "x":
        pts = [P(fixed, a0, z0), P(fixed, a1, z0), P(fixed, a1, z1), P(fixed, a0, z1)]
    else:
        pts = [P(a0, fixed, z0), P(a1, fixed, z0), P(a1, fixed, z1), P(a0, fixed, z1)]
    poly(pts, fill, opacity=opacity, stroke=stroke, sw=sw)


def box(x0, y0, x1, y1, z0, z1, base, top=None, fx=None, fy=None, edge=None):
    top = top or shade(base, 0.26)
    fy = fy or shade(base, 0.06)
    fx = fx or shade(base, -0.13)
    poly([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], fy,
         stroke=edge, sw=0.6 if edge else 0)
    poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], fx,
         stroke=edge, sw=0.6 if edge else 0)
    poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], top,
         stroke=edge, sw=0.6 if edge else 0)


def floor_rect(x0, y0, x1, y1, z, fill, opacity=None, stroke=None, sw=0.5):
    poly([P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)], fill,
         opacity=opacity, stroke=stroke, sw=sw)


def shadow(x0, y0, x1, y1, z=0.01, opacity=0.14):
    poly([P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)], "#6B4520", opacity=opacity)


# ------------------------------------------------------------------ palette
WOOD = "#D49B63"
WOOD_T = "#E3B27F"
WOOD_D = "#B07D4E"
WHITE = "#FBF7F0"
CREAM = "#F1E7D8"
SAGE = "#93A88C"
SAGE_D = "#7A9174"
GREEN = "#6E9B54"
GREEN_D = "#527A45"
PINK = "#FFC2D6"
PINK_D = "#F08AAA"
INK = "#4E3F45"
NAVY = "#2C3554"
GLASS = "#CFE4EA"


def plant_pot(x, y, z0=0.0, r=0.22, h=0.55, pot="#CB8F6B", leaves=3, green=GREEN, size=1.0):
    box(x - r, y - r, x + r, y + r, z0, z0 + h, pot, top=shade(pot, 0.22))
    cx, cy = P(x, y, z0 + h)
    for i, (dx, dy, rr) in enumerate([(-0.30, 0.02, 1.0), (0.28, -0.06, 1.05), (0.02, 0.26, 0.9), (-0.05, -0.24, 0.85)]):
        if i >= leaves:
            break
        ellipse(cx + dx * 26 * size, cy - 10 * size + dy * 14 * size, 11 * rr * size, 10 * rr * size,
                green if i % 2 == 0 else shade(green, -0.12))
    ellipse(cx, cy - 14 * size, 9 * size, 8.5 * size, shade(green, 0.08))


# ------------------------------------------------------------------ floor
poly([P(12, 0, 0), P(12, 12, 0), P(12, 12, -0.7), P(12, 0, -0.7)], "#EDE4D7")
poly([P(0, 12, 0), P(12, 12, 0), P(12, 12, -0.7), P(0, 12, -0.7)], "#FAF5EC")

step = 0.62
i = 0
y = 0.0
while y < 12 - 1e-6:
    c = "#E7C193" if i % 2 == 0 else "#DFB583"
    floor_rect(0, y, 12, min(y + step, 12), 0, c)
    line(P(0, y, 0), P(12, y, 0), "#C69A6B", 0.9, opacity=0.55)
    i += 1
    y += step
for (px, py) in [(4.0, 0.62), (8.5, 1.86), (2.2, 3.1), (6.4, 4.34), (9.6, 5.58), (3.4, 6.82), (7.0, 8.06), (1.2, 9.3)]:
    line(P(px, py, 0), P(px, py + step, 0), "#CCA478", 0.8, opacity=0.4)

# ------------------------------------------------------------------ walls
poly([P(0, 0, 0), P(0, 12, 0), P(0, 12, WALL_H), P(0, 0, WALL_H)], "#FDF8F0")
poly([P(0, 0, 0), P(12, 0, 0), P(12, 0, WALL_H), P(0, 0, WALL_H)], "#F5EBDC")
line(P(0, 0, 0), P(0, 0, WALL_H), "#E0D5C4", 1.0, opacity=0.8)
line(P(0, 0, WALL_H), P(0, 12, WALL_H), "#E6DACA", 1.4)
line(P(0, 0, WALL_H), P(12, 0, WALL_H), "#DED1BF", 1.4)
rect_in_plane("x", 0, 0, 12, 0, 0.3, "#EFE4D3")
rect_in_plane("y", 0, 0, 12, 0, 0.3, "#E6DAC7")

# window (left wall)
rect_in_plane("x", 0, 5.2, 8.4, 1.75, 4.3, "#B9AD98")
rect_in_plane("x", 0, 5.34, 8.26, 1.87, 4.18, "#DCEDF2")
line(P(0, 6.8, 1.87), P(0, 6.8, 4.18), "#B9AD98", 1.5)
line(P(0, 5.34, 3.02), P(0, 8.26, 3.02), "#B9AD98", 1.5)
rect_in_plane("x", 0, 5.05, 8.55, 1.62, 1.78, "#F4ECDF")

# art above Mango's desk (right wall)
rect_in_plane("y", 0, 4.95, 6.65, 2.55, 4.15, "#C29A6E")
rect_in_plane("y", 0, 5.06, 6.54, 2.66, 4.04, "#EDF1E4")
poly([P(5.06, 0, 2.66), P(6.54, 0, 2.66), P(5.06, 0, 3.3)], "#A8C39A", opacity=0.95)
poly([P(5.7, 0, 2.66), P(6.54, 0, 2.66), P(6.54, 0, 3.05)], "#8CB07F", opacity=0.95)
ellipse(*P(6.22, 0, 3.62), 5.5, 5.5, "#F0C382")

# floating shelf on the right wall above the lounge
rect_in_plane("y", 0, 8.5, 10.6, 2.85, 2.95, "#D9B98D")
rect_in_plane("y", 0, 8.5, 10.6, 2.75, 2.85, "#C6A276")
bx = 8.62
for idx, h in enumerate([0.34, 0.3, 0.38, 0.28]):
    col = ["#C58A6B", "#93A79E", "#CBA85F", "#A0913E"][idx]
    box(bx, 0.16, bx + 0.1, 0.3, 2.95, 2.95 + h, col, top=shade(col, 0.2), fx=shade(col, -0.12))
    bx += 0.13
plant_pot(10.25, 0.24, z0=2.95, r=0.16, h=0.24, leaves=3, size=0.6)

# ------------------------------------------------------------------ meeting room
MR_X0, MR_Y0, MR_X1, MR_Y1 = 0.55, 0.45, 3.35, 4.35
floor_rect(MR_X0, MR_Y0, MR_X1, MR_Y1, 0.015, "#DCC29B", opacity=0.5)
# rug inside
floor_rect(1.0, 1.0, 2.95, 3.8, 0.025, "#D8CBB2", opacity=0.75)
# table
shadow(1.1, 1.55, 2.85, 3.5, opacity=0.07)
box(1.1, 1.6, 2.85, 3.45, 1.3, 1.46, WOOD, top=shade(WOOD, 0.3))
for (lx, ly) in [(1.25, 1.75), (2.7, 1.75), (1.25, 3.3), (2.7, 3.3)]:
    box(lx - 0.06, ly - 0.06, lx + 0.06, ly + 0.06, 0, 1.3, WOOD_D, top=WOOD_D, fx=WOOD_D, fy=WOOD_D)
# laptop + papers on the meeting table
floor_rect(1.5, 2.1, 2.1, 2.55, 1.48, "#C7CCD4")
poly([P(1.5, 2.55, 1.48), P(2.1, 2.55, 1.48), P(2.1, 2.55, 1.95), P(1.5, 2.55, 1.95)], "#3C4453")
floor_rect(2.2, 2.7, 2.65, 3.1, 1.47, "#FDFBF6", stroke="#DCD4C6", sw=0.5)
# chairs
for (cx0, cy0) in [(0.72, 2.5), (3.12, 2.5), (1.35, 1.15), (2.6, 3.85)]:
    box(cx0 - 0.28, cy0 - 0.28, cx0 + 0.28, cy0 + 0.28, 0, 0.42, "#B7A98F", top="#C8BBA1", fx="#A89A80", fy="#B0A289")
    box(cx0 - 0.28, cy0 - 0.28, cx0 + 0.28, cy0 - 0.08, 0.42, 1.12, SAGE, top=shade(SAGE, 0.16), fx=SAGE_D, fy=shade(SAGE, 0.05))
plant_pot(0.85, 0.95, r=0.18, h=0.45, leaves=3, size=0.8)
# glass
gl = 2.9
poly([P(MR_X0, MR_Y1, 0), P(MR_X1, MR_Y1, 0), P(MR_X1, MR_Y1, gl), P(MR_X0, MR_Y1, gl)], GLASS, opacity=0.22,
     stroke="#8FA7AC", sw=1.3)
poly([P(MR_X1, MR_Y0, 0), P(MR_X1, MR_Y1, 0), P(MR_X1, MR_Y1, gl), P(MR_X1, MR_Y0, gl)], GLASS, opacity=0.28,
     stroke="#8FA7AC", sw=1.3)
for mx in (1.55, 2.45):
    line(P(mx, MR_Y1, 0), P(mx, MR_Y1, gl), "#8FA7AC", 1.2, opacity=0.85)
line(P(MR_X0, MR_Y1, gl), P(MR_X1, MR_Y1, gl), "#7E969C", 1.9)
line(P(MR_X1, MR_Y0, gl), P(MR_X1, MR_Y1, gl), "#7E969C", 1.9)
line(P(MR_X1, 2.35, 0), P(MR_X1, 2.35, gl), "#8FA7AC", 1.2, opacity=0.85)
poly([P(1.0, MR_Y1, 0.5), P(1.75, MR_Y1, gl - 0.25), P(2.05, MR_Y1, gl - 0.25), P(1.3, MR_Y1, 0.5)],
     "#FFFFFF", opacity=0.20)

# ------------------------------------------------------------------ bookshelf (right wall)
BX0, BX1, BD = 8.6, 10.5, 0.6
box(BX0, 0.02, BX1, BD, 0, 3.45, "#EADFCE", top="#F3EBDD", fx="#DACEBB", fy="#E2D6C4")
for zz in (0.06, 1.1, 2.14):
    rect_in_plane("y", BD - 0.04, BX0 + 0.07, BX1 - 0.07, zz, zz + 0.98, "#F7F0E4", opacity=0.8)
bx = BX0 + 0.16
for idx, h in enumerate([0.6, 0.66, 0.52, 0.62, 0.55]):
    col = ["#C0866B", "#8FA6A0", "#C9A75F", "#9C8CB0", "#BE8A6E"][idx]
    box(bx, BD - 0.34, bx + 0.115, BD - 0.13, 1.12, 1.12 + h, col, top=shade(col, 0.22), fx=shade(col, -0.12), fy=shade(col, 0.06))
    bx += 0.145
bx = BX0 + 0.2
for idx, h in enumerate([0.52, 0.6, 0.46]):
    col = ["#8FA6A0", "#C9A75F", "#B08C8C"][idx]
    box(bx, BD - 0.32, bx + 0.125, BD - 0.13, 2.16, 2.16 + h, col, top=shade(col, 0.22), fx=shade(col, -0.12))
    bx += 0.155
plant_pot(9.55, 0.3, z0=1.12, r=0.16, h=0.24, leaves=3, size=0.55)
plant_pot(10.15, 0.3, z0=3.45, r=0.15, h=0.22, leaves=3, size=0.55, pot="#D7C4A8")

# tall plant by the right wall
plant_pot(11.05, 0.75, r=0.26, h=0.7, leaves=4, size=1.25)

# ------------------------------------------------------------------ characters
def ch_group(kind, delay):
    out.append(f'<g class="ch {kind}" style="--d:{delay}"><g class="bob">')


def ch_end():
    out.append("</g></g>")


def eyes(cx, cy, gap, rx, ry, color=INK, cls="blink"):
    out.append(f'<g class="{cls}"><ellipse cx="{f(cx - gap)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{color}"/>'
               f'<ellipse cx="{f(cx + gap)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{color}"/></g>')


def char_mango(x, y, z=0.0, s=1.45, delay="0s"):
    cx, cy = P(x, y, z)
    ch_group("mango", delay)
    ellipse(cx, cy + 1, 11 * s, 3.4 * s, "#7A5230", opacity=0.13)
    sw = 15 * s
    out.append(f'<path d="M{f(cx)},{f(cy - 6 * s)} L{f(cx)},{f(cy - 34 * s)}" stroke="{PINK}" stroke-width="{f(sw)}" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="M{f(cx - 8 * s)},{f(cy - 45 * s)} L{f(cx + 8 * s)},{f(cy - 45 * s)}" stroke="{PINK_D}" stroke-width="{f(5.5 * s)}" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="M{f(cx - 13 * s)},{f(cy - 37 * s)} L{f(cx + 13 * s)},{f(cy - 37 * s)}" stroke="{PINK_D}" stroke-width="{f(5.5 * s)}" stroke-linecap="round" fill="none"/>')
    eyes(cx, cy - 23 * s, 3.8 * s, 2.4 * s, 2.9 * s)
    ellipse(cx - 7.6 * s, cy - 15 * s, 2.9 * s, 1.9 * s, "#FF93B0", opacity=0.7)
    ellipse(cx + 7.6 * s, cy - 15 * s, 2.9 * s, 1.9 * s, "#FF93B0", opacity=0.7)
    ch_end()


def char_bear(x, y, z=0.0, s=1.1, delay="0s"):
    cx, cy = P(x, y, z)
    ch_group("bear", delay)
    ellipse(cx, cy + 1, 10 * s, 3.2 * s, "#7A5230", opacity=0.13)
    ellipse(cx, cy - 15 * s, 13 * s, 15 * s, "#C9976E")
    ellipse(cx - 9.5 * s, cy - 28 * s, 5.2 * s, 5.2 * s, "#C9976E")
    ellipse(cx + 9.5 * s, cy - 28 * s, 5.2 * s, 5.2 * s, "#C9976E")
    ellipse(cx - 9.5 * s, cy - 28 * s, 2.4 * s, 2.4 * s, "#E5C3A3")
    ellipse(cx + 9.5 * s, cy - 28 * s, 2.4 * s, 2.4 * s, "#E5C3A3")
    ellipse(cx, cy - 9 * s, 6 * s, 5 * s, "#E1B995", opacity=0.8)
    eyes(cx, cy - 17 * s, 4.2 * s, 2.0 * s, 2.5 * s)
    ellipse(cx, cy - 10.5 * s, 2.0 * s, 1.4 * s, "#7A5A44")
    ch_end()


def char_bunny(x, y, z=0.0, s=1.05, delay="0s"):
    cx, cy = P(x, y, z)
    ch_group("bunny", delay)
    ellipse(cx, cy + 1, 9 * s, 3.0 * s, "#7A5230", opacity=0.13)
    for dx in (-1, 1):
        out.append(f'<ellipse cx="{f(cx + dx * 5 * s)}" cy="{f(cy - 33 * s)}" rx="{f(3.6 * s)}" ry="{f(10 * s)}" fill="#FDFAF4"/>')
        out.append(f'<ellipse cx="{f(cx + dx * 5 * s)}" cy="{f(cy - 33 * s)}" rx="{f(1.7 * s)}" ry="{f(6.5 * s)}" fill="#FFD2DE"/>')
    ellipse(cx, cy - 14 * s, 11.5 * s, 12.5 * s, "#FAF5EC")
    eyes(cx, cy - 16.5 * s, 3.8 * s, 1.9 * s, 2.4 * s, color="#5A4A50")
    ellipse(cx, cy - 11 * s, 1.7 * s, 1.2 * s, "#E596A5")
    ch_end()


def char_chick(x, y, z=0.0, s=1.15, delay="0s"):
    cx, cy = P(x, y, z)
    ch_group("point", delay)
    ellipse(cx, cy + 1, 9.5 * s, 3.0 * s, "#7A5230", opacity=0.13)
    # legs
    for dx in (-1, 1):
        out.append(f'<path d="M{f(cx + dx * 3.5 * s)},{f(cy - 6 * s)} L{f(cx + dx * 3.5 * s)},{f(cy - 1 * s)}" stroke="#E6AE55" stroke-width="{f(3.4 * s)}" stroke-linecap="round"/>')
    # arms
    out.append(f'<path d="M{f(cx - 5 * s)},{f(cy - 16 * s)} q{f(-6 * s)},{f(3 * s)} {f(-7 * s)},{f(7 * s)}" stroke="#EFBE63" stroke-width="{f(4 * s)}" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="M{f(cx + 5 * s)},{f(cy - 16 * s)} q{f(6 * s)},{f(3 * s)} {f(7 * s)},{f(7 * s)}" stroke="#EFBE63" stroke-width="{f(4 * s)}" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="M{f(cx)},{f(cy - 30 * s)} q{f(2 * s)},{f(-5 * s)} {f(0.5 * s)},{f(-7 * s)}" stroke="#EFBE63" stroke-width="{f(3 * s)}" stroke-linecap="round" fill="none"/>')
    ellipse(cx, cy - 19 * s, 11.5 * s, 12.5 * s, "#F7CE79")
    ellipse(cx, cy - 20 * s, 8.5 * s, 9.5 * s, "#FBE0A4", opacity=0.5)
    eyes(cx, cy - 21 * s, 3.8 * s, 1.9 * s, 2.4 * s)
    ellipse(cx - 7 * s, cy - 15 * s, 2.2 * s, 1.6 * s, "#E89B57", opacity=0.75)
    ellipse(cx + 7 * s, cy - 15 * s, 2.2 * s, 1.6 * s, "#E89B57", opacity=0.75)
    ch_end()


def char_cat(x, y, z=0.0, s=1.05, delay="0s"):
    cx, cy = P(x, y, z)
    ch_group("cat", delay)
    ellipse(cx, cy + 1, 11 * s, 3.6 * s, "#7A5230", opacity=0.10)
    ellipse(cx, cy - 10 * s, 12.5 * s, 12 * s, "#F2E4CD")
    out.append(f'<path d="M{f(cx - 10 * s)},{f(cy - 17 * s)} l{f(-1 * s)},{f(-9 * s)} l{f(8 * s)},{f(4 * s)} z" fill="#F2E4CD"/>')
    out.append(f'<path d="M{f(cx + 10 * s)},{f(cy - 17 * s)} l{f(1 * s)},{f(-9 * s)} l{f(-8 * s)},{f(4 * s)} z" fill="#F2E4CD"/>')
    out.append(f'<path d="M{f(cx - 9 * s)},{f(cy - 18 * s)} l{f(-0.5 * s)},{f(-5 * s)} l{f(4.5 * s)},{f(2.5 * s)} z" fill="#F3C7CE"/>')
    out.append(f'<path d="M{f(cx + 9 * s)},{f(cy - 18 * s)} l{f(0.5 * s)},{f(-5 * s)} l{f(-4.5 * s)},{f(2.5 * s)} z" fill="#F3C7CE"/>')
    eyes(cx, cy - 12 * s, 4.4 * s, 2.0 * s, 2.5 * s, color="#5A4A3E")
    ellipse(cx, cy - 7 * s, 1.8 * s, 1.2 * s, "#DFA0A0")
    out.append(f'<path d="M{f(cx + 9 * s)},{f(cy - 4 * s)} q{f(9 * s)},{f(-3 * s)} {f(8 * s)},{f(-11 * s)}" stroke="#F2E4CD" stroke-width="{f(4 * s)}" fill="none" stroke-linecap="round"/>')
    ch_end()


def chair(x, y, w=0.3, back="+y", color="#B9C3BC"):
    box(x - w, y - w, x + w, y + w, 0.42, 0.56, color, top=shade(color, 0.18))
    for (dx, dy) in [(-w + 0.05, -w + 0.05), (w - 0.05, -w + 0.05), (-w + 0.05, w - 0.05), (w - 0.05, w - 0.05)]:
        box(x + dx - 0.03, y + dy - 0.03, x + dx + 0.03, y + dy + 0.03, 0, 0.42, shade(color, -0.12))
    if back == "+y":
        box(x - w, y + w - 0.1, x + w, y + w, 0.56, 1.35, shade(color, -0.03), top=shade(color, 0.12))


# ------------------------------------------------------------------ Mango desk
MX0, MY0, MX1, MY1 = 4.85, 1.35, 7.05, 3.35
char_mango(5.95, 1.0, z=0.0, delay="0s")
shadow(MX0, MY0, MX1, MY1, opacity=0.09)
box(MX0, MY0, MX1, MY1, 1.32, 1.48, WOOD, top=shade(WOOD, 0.3))
for (lx, ly) in [(MX0 + 0.1, MY0 + 0.1), (MX1 - 0.1, MY0 + 0.1), (MX0 + 0.1, MY1 - 0.1), (MX1 - 0.1, MY1 - 0.1)]:
    box(lx - 0.065, ly - 0.065, lx + 0.065, ly + 0.065, 0, 1.32, WOOD_D, top=WOOD_D, fx=WOOD_D, fy=WOOD_D)
# drawers
box(6.15, 2.3, 6.85, 3.15, 0, 1.18, "#F0E7D8", top="#F9F2E7", fx="#E3D9C8", fy="#EBE1D1")
line(P(6.15, 2.72, 0.62), P(6.85, 2.72, 0.62), "#D3C7B3", 1.0)
# laptop (facing Mango)
LX, LY = 5.28, 2.15
floor_rect(LX, LY, LX + 0.92, LY + 0.56, 1.5, "#C3C8D1")
poly([P(LX, LY + 0.56, 1.5), P(LX + 0.92, LY + 0.56, 1.5), P(LX + 0.92, LY + 0.56, 2.02), P(LX, LY + 0.56, 2.02)], "#39414F")
poly([P(LX + 0.07, LY + 0.56, 1.56), P(LX + 0.85, LY + 0.56, 1.56), P(LX + 0.85, LY + 0.56, 1.97), P(LX + 0.07, LY + 0.56, 1.97)],
     "#7F8CA6", opacity=0.9)
# mug + plant
box(6.55, 1.65, 6.75, 1.85, 1.48, 1.72, "#FFFFFF", top="#F2F5F7", fx="#E4E8EC", fy="#F6F8FA")

# ------------------------------------------------------------------ Studio.W.
SX0, SY0, SX1, SY1 = 4.05, 5.45, 5.95, 6.95
char_bear(4.5, 5.15, z=0.0, delay="0.6s")
shadow(SX0, SY0, SX1, SY1, opacity=0.08)
box(SX0, SY0, SX1, SY1, 1.2, 1.36, WOOD, top=shade(WOOD, 0.28))
for (lx, ly) in [(SX0 + 0.1, SY0 + 0.1), (SX1 - 0.1, SY0 + 0.1), (SX0 + 0.1, SY1 - 0.1), (SX1 - 0.1, SY1 - 0.1)]:
    box(lx - 0.06, ly - 0.06, lx + 0.06, ly + 0.06, 0, 1.2, WOOD_D, top=WOOD_D, fx=WOOD_D, fy=WOOD_D)
# monitor facing away + laptop at the side
LX2, LY2 = 4.15, 5.75
floor_rect(LX2, LY2, LX2 + 0.78, LY2 + 0.5, 1.38, "#C6CBD4")
poly([P(LX2 + 0.78, LY2, 1.38), P(LX2 + 0.78, LY2 + 0.5, 1.38), P(LX2 + 0.78, LY2 + 0.5, 1.92), P(LX2 + 0.78, LY2, 1.92)], "#39414F")
floor_rect(5.0, 5.9, 5.5, 6.35, 1.38, "#FDFBF6", stroke="#DCD4C6", sw=0.5)
floor_rect(5.05, 5.85, 5.55, 6.3, 1.39, "#FFFFFF", stroke="#DCD4C6", sw=0.5)
line(P(5.15, 6.0, 1.4), P(5.42, 6.0, 1.4), "#C8C0B2", 1.0)
plant_pot(3.75, 5.55, z0=1.36, r=0.13, h=0.2, leaves=3, size=0.5)

# ------------------------------------------------------------------ 플라워
FX0, FY0, FX1, FY1 = 1.5, 6.25, 3.0, 7.55
char_bunny(2.05, 5.95, z=0.0, delay="1.2s")
shadow(FX0, FY0, FX1, FY1, opacity=0.08)
box(FX0, FY0, FX1, FY1, 1.16, 1.3, WHITE, top="#FFFFFF", fx="#EEE6DA", fy="#F6EFE4")
for (lx, ly) in [(FX0 + 0.1, FY0 + 0.1), (FX1 - 0.1, FY0 + 0.1), (FX0 + 0.1, FY1 - 0.1), (FX1 - 0.1, FY1 - 0.1)]:
    box(lx - 0.055, ly - 0.055, lx + 0.055, ly + 0.055, 0, 1.16, "#DCD3C4", top="#DCD3C4", fx="#DCD3C4", fy="#DCD3C4")
plant_pot(2.8, 7.35, z0=1.3, r=0.15, h=0.24, leaves=3, size=0.55)
floor_rect(1.72, 6.45, 2.16, 6.9, 1.32, "#F0AFA8", stroke="#E0A099", sw=0.5)
floor_rect(1.78, 6.4, 2.22, 6.85, 1.33, "#F7C4BE", stroke="#E8AFA8", sw=0.5)

# ------------------------------------------------------------------ 포인트
char_chick(7.05, 4.35, delay="0.9s")

# ------------------------------------------------------------------ lounge
floor_rect(7.5, 3.4, 11.15, 7.5, 0.02, "#E6D8C2")
floor_rect(7.68, 3.58, 10.98, 7.32, 0.03, "#F0E5D2")
SF_X0, SF_X1 = 8.15, 10.35
SF_Y0, SF_Y1 = 4.1, 6.5
shadow(SF_X0, SF_Y0, SF_X1, SF_Y1 + 0.15, opacity=0.09)
box(SF_X0, SF_Y0, SF_X1, SF_Y1, 0.12, 0.6, "#EDE3D2", top="#F6EEDF", fx="#DDD1BC", fy="#E7DCC8")
box(SF_X0 + 0.14, SF_Y0 + 0.14, SF_X1 - 0.14, SF_Y1 - 0.1, 0.6, 0.94, "#FCF8EF", top="#FFFDF8", fx="#EDE4D2", fy="#F5EEE0")
box(SF_X0, SF_Y0, SF_X1, SF_Y0 + 0.34, 0.94, 1.72, "#F5ECDC", top="#FBF6EA", fx="#E4D9C4", fy="#EEE4D1")
box(SF_X0, SF_Y0, SF_X0 + 0.26, SF_Y1, 0.6, 1.28, "#F5ECDC", top="#FBF6EA", fx="#E2D7C1", fy="#ECE2CF")
box(SF_X1 - 0.26, SF_Y0, SF_X1, SF_Y1, 0.6, 1.28, "#F5ECDC", top="#FBF6EA", fx="#E0D5BF", fy="#EAE0CC")
box(8.4, 4.6, 8.78, 5.1, 0.94, 1.26, "#D9C7A8", top="#E6D6BA", fx="#CBB897", fy="#D3C1A0")
box(9.75, 4.6, 10.13, 5.1, 0.94, 1.26, "#C3D0BC", top="#D2DDCB", fx="#B7C4B0", fy="#BFCCB8")
char_cat(9.25, 5.6, z=0.94, delay="1.6s")
# side table
box(7.62, 6.75, 8.02, 7.15, 0, 0.8, "#E2D3B9", top="#EFE4D1", fx="#D3C3A8", fy="#DACBB1")
box(7.7, 6.83, 7.9, 7.03, 0.8, 0.97, "#FFFFFF", top="#F3F5F7")
# floor lamp
LX3, LY3 = 10.85, 3.15
line(P(LX3, LY3, 0), P(LX3, LY3, 3.0), "#8A8175", 1.8)
ellipse(*P(LX3, LY3, 0.02), 9, 4, "#B4A894", opacity=0.55)
poly([P(LX3 - 0.3, LY3, 2.95), P(LX3 + 0.3, LY3, 2.95), P(LX3 + 0.4, LY3, 3.5), P(LX3 - 0.4, LY3, 3.5)], "#F8ECD6")
poly([P(LX3 - 0.4, LY3, 3.5), P(LX3 + 0.4, LY3, 3.5), P(LX3, LY3, 3.66)], "#F3E1C5")

# ------------------------------------------------------------------ front greenery
box(0.12, 8.3, 0.98, 11.2, 0, 0.72, "#F7F2E8", top="#FCF8F0", fx="#EAE3D5", fy="#F2ECDF")
for py_ in (8.62, 9.3, 9.98, 10.66):
    for i, (dx, r) in enumerate([(0.28, 10), (0.58, 11), (0.82, 9)]):
        ellipse(*P(0.12 + dx, py_, 1.0 + (i % 3) * 0.1), r, r * 0.95,
                GREEN if (i + int(py_ * 3)) % 2 == 0 else GREEN_D, opacity=0.95)
box(10.55, 8.05, 11.35, 8.85, 0, 0.6, "#E6D9C4", top="#F0E6D4", fx="#D8CAB2", fy="#DFD2BB")
plant_pot(10.95, 8.45, z0=0.6, r=0.26, h=0.35, leaves=4, size=1.05)
plant_pot(3.5, 8.6, r=0.22, h=0.55, leaves=3, size=0.9, pot="#D6BFA4")

SVG_HEAD = ('<svg id="office" viewBox="%s" xmlns="http://www.w3.org/2000/svg" role="img" '
            'aria-label="아이소메트릭 사무실 일러스트">' % VIEWBOX)
scene = SVG_HEAD + "".join(out) + "</svg>"

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        open(sys.argv[1], "w", encoding="utf-8").write(scene)
    else:
        print(scene)
