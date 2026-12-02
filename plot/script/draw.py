# -*- coding: utf-8 -*-
"""四桩方格：对角两根高桩(8)，高度4等高圈，两圈分开，正中留空。"""
import sys
sys.path.insert(0, '/tmp/pylibs')
from PIL import Image, ImageDraw, ImageFont
import math

# ---------------------------------------------------------------- 几何核对
right = [(2.0, 0.5), (1.5, 0.0), (1.0, 0.5), (1.5, 1.0)]   # 东 南 西 北
left  = [(1.0, 1.5), (0.5, 1.0), (0.0, 1.5), (0.5, 2.0)]   # 东 南 西 北（按题述顺序）

def poly_stats(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    area = abs(a) / 2
    length = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        length += math.hypot(x2 - x1, y2 - y1)
    return area, length

ar, lr = poly_stats(right)
al, ll = poly_stats(left)
print(f"右圈 area={ar:.4f} length={lr:.4f}")
print(f"左圈 area={al:.4f} length={ll:.4f}")
print(f"面积合计={ar+al:.4f}  长度合计={lr+ll:.4f}")
assert abs(ar - 0.5) < 1e-9 and abs(al - 0.5) < 1e-9
assert abs(lr - 2 * math.sqrt(2)) < 1e-9 and abs(ll - 2 * math.sqrt(2)) < 1e-9
assert set(right).isdisjoint(set(left)), "两圈共用了折点"

def on_segment(p, a, b, tol=1e-9):
    px, py = p; ax, ay = a; bx, by = b
    cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    if abs(cross) > tol:
        return False
    return (min(ax, bx) - tol <= px <= max(ax, bx) + tol and
            min(ay, by) - tol <= py <= max(ay, by) + tol)

def on_polyline(p, pts):
    return any(on_segment(p, pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))

center = (1.0, 1.0)
assert not on_polyline(center, right) and not on_polyline(center, left)
print("正中 (1,1) 不落在任何一条折线上：OK")

# 桩在圈外：菱形内部点满足到中心的曼哈顿距离 < 0.5
def inside_diamond(p, c):
    return abs(p[0] - c[0]) + abs(p[1] - c[1]) < 0.5 - 1e-12

piles = {(0, 0): 0, (1, 0): 8, (0, 1): 8, (1, 1): 0}
assert not inside_diamond((1, 0), (1.5, 0.5))
assert not inside_diamond((0, 1), (0.5, 1.5))
assert not any(inside_diamond(p, (1.5, 0.5)) or inside_diamond(p, (0.5, 1.5))
               for p in [(0, 0), (1, 1)])
print("四根桩都不在任何一圈内部：OK")
assert (1.5, 0.5) not in right and (0.5, 1.5) not in left   # 旗子在圈心，不在折点上

# ---------------------------------------------------------------- 画布参数
SS = 2                      # 超采样
S = 520 * SS                # 每世界单位像素
OX = 340 * SS
TOP = 250 * SS
W, H = 1700 * SS, 1820 * SS

def X(wx): return OX + wx * S
def Y(wy): return TOP + (2.0 - wy) * S
def P(p):  return (X(p[0]), Y(p[1]))

FONT_R = "/workspace/plot/fonts/NotoSansSC-Regular.otf"
FONT_B = "/workspace/plot/fonts/NotoSansSC-Bold.otf"
def font(sz, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, sz * SS)

C_GRID_FILL = "#f7f9fb"
C_GRID      = "#7f8c8d"
C_FRAME     = "#b2babb"
C_CROSS     = "#cfd8dc"
C_RIGHT     = "#1565c0"
C_LEFT      = "#2e7d32"
C_HI        = "#c62828"
C_LO        = "#455a64"
C_RING      = "#e67e22"
C_COORD     = "#546e7a"
C_TEXT      = "#263238"

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def dashed_rect(x0, y0, x1, y1, color, width, dash=14, gap=10):
    def dashed_line(a, b):
        ax, ay = a; bx, by = b
        total = math.hypot(bx - ax, by - ay)
        n = int(total // (dash + gap))
        ux, uy = (bx - ax) / total, (by - ay) / total
        for i in range(n + 1):
            t0 = i * (dash + gap)
            t1 = min(t0 + dash, total)
            if t0 < total:
                d.line([(ax + ux * t0, ay + uy * t0),
                        (ax + ux * t1, ay + uy * t1)], fill=color, width=width)
    p0, p1, p2, p3 = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    for a, b in [(p0, p1), (p1, p2), (p2, p3), (p3, p0)]:
        dashed_line(a, b)

def dotted_line(a, b, color, width=2, dot=7, gap=9):
    ax, ay = a; bx, by = b
    total = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / total, (by - ay) / total
    t = 0.0
    while t < total:
        cx, cy = ax + ux * t, ay + uy * t
        d.ellipse([cx - dot, cy - dot, cx + dot, cy + dot], fill=color)
        t += dot * 2 + gap

def text(ws, s, f, fill, anchor="mm"):
    d.text((X(ws[0]), Y(ws[1])), s, font=f, fill=fill, anchor=anchor)

# ---------- 外框 2x2（虚线）与方格 1x1
dashed_rect(X(0), Y(2), X(2), Y(0), C_FRAME, 2 * SS)
d.rectangle([X(0), Y(1), X(1), Y(0)], fill=C_GRID_FILL, outline=C_GRID, width=3 * SS)
# 象限分隔虚线 x=1、y=1
dotted_line(P((1, 0)), P((1, 2)), C_CROSS)
dotted_line(P((0, 1)), P((2, 1)), C_CROSS)
# 重画方格边线压在虚线上
d.rectangle([X(0), Y(1), X(1), Y(0)], outline=C_GRID, width=3 * SS)

# ---------- 两条分开的折线（无填充）
def draw_loop(pts, color):
    pix = [P(p) for p in pts]
    d.line(pix + [pix[0]], fill=color, width=5 * SS, joint="curve")
    r = 0.024
    for wx, wy in pts:
        d.ellipse([X(wx) - r * S, Y(wy) - r * S, X(wx) + r * S, Y(wy) + r * S],
                  fill=color, outline="white", width=2 * SS)

draw_loop(right, C_RIGHT)
draw_loop(left, C_LEFT)

# ---------- 正中空心小圆（(1,1) 同时是右远 0 号桩位）
# 先垫白遮住穿入环内的点状参考线，保持环内干净；再补回交于该点的两条方格边线
ring_r = 0.085
d.ellipse([X(1) - ring_r * S, Y(1) - ring_r * S,
           X(1) + ring_r * S, Y(1) + ring_r * S], fill="white")
# 交于该点的两条方格边线在环缘处截断，保持环内纯白、只留桩点
d.line([P((0, 1)), (X(1) - ring_r * S, Y(1))], fill=C_GRID, width=3 * SS)   # 方格北边 y=1
d.line([P((1, 0)), (X(1), Y(1) + ring_r * S)], fill=C_GRID, width=3 * SS)   # 方格右边 x=1
d.ellipse([X(1) - ring_r * S, Y(1) - ring_r * S,
           X(1) + ring_r * S, Y(1) + ring_r * S],
          outline=C_RING, width=4 * SS)
pr = 0.028
d.ellipse([X(1) - pr * S, Y(1) - pr * S, X(1) + pr * S, Y(1) + pr * S], fill="#111111")

# ---------- 四根桩（小点）与高度
for (wx, wy), h in piles.items():
    if (wx, wy) == (1, 1):
        continue  # 已画在空心圆环中心
    r = 0.032
    d.ellipse([X(wx) - r * S, Y(wy) - r * S, X(wx) + r * S, Y(wy) + r * S], fill="#111111")

f_h = font(26, True)
text((0.0, -0.18), "0", f_h, C_LO)
text((1.0, -0.18), "8", f_h, C_HI)
text((-0.04, 1.16), "8", f_h, C_HI, anchor="ra")
text((1.18, 1.18), "0", f_h, C_LO, anchor="la")
f_cap = font(17)
text((1.16, 0.85), "正中留空", f_cap, C_RING, anchor="la")

# ---------- 折点坐标（四位小数）
f_c = font(17)
coords = [
    ((2.06, 0.62), "2.0000, 0.5000", "la"),   # 右圈 东
    ((1.50, -0.06), "1.5000, 0.0000", "ma"),  # 右圈 南
    ((0.94, 0.50), "1.0000, 0.5000", "ra"),   # 右圈 西
    ((1.50, 1.07), "1.5000, 1.0000", "ms"),   # 右圈 北
    ((1.06, 1.50), "1.0000, 1.5000", "la"),   # 左圈 东
    ((0.50, 0.93), "0.5000, 1.0000", "ma"),   # 左圈 南
    ((-0.06, 1.34), "0.0000, 1.5000", "ra"),  # 左圈 西
    ((0.50, 2.07), "0.5000, 2.0000", "ms"),   # 左圈 北
]
for ws, s, anc in coords:
    text(ws, s, f_c, C_COORD, anchor=anc)

# ---------- 折线长度
f_l = font(24, True)
text((2.06, 0.38), "2.8284", f_l, C_RIGHT, anchor="la")
text((-0.06, 1.62), "2.8284", f_l, C_LEFT, anchor="ra")

# ---------- 旗子（圈心，不在桩上、不在折点上）
def flag(cx, cy, color):
    pole = [(cx, cy - 0.13), (cx, cy + 0.13)]
    d.line([P(pole[0]), P(pole[1])], fill=color, width=3 * SS)
    tri = [(cx, cy - 0.13), (cx + 0.15, cy - 0.075), (cx, cy - 0.02)]
    d.polygon([P(t) for t in tri], fill=color)

flag(1.5, 0.5, C_RIGHT)
flag(0.5, 1.5, C_LEFT)
f_f = font(19, True)
text((1.5, 0.72), "右旗", f_f, C_RIGHT)
text((0.5, 1.72), "左旗", f_f, C_LEFT)

# ---------- 边缘名称、刻度
f_e = font(20, True)
text((1.0, -0.38), "近处边缘", f_e, C_GRID)
text((1.0, 2.22), "远处边缘", f_e, C_GRID)
f_t = font(16)
for tx in (0, 1, 2):
    text((tx, -0.05), str(tx) + ".0", f_t, C_COORD)
for ty in (0, 1, 2):
    text((-0.07, ty), str(ty) + ".0", f_t, C_COORD, anchor="rm")

# ---------- 标题与数据栏
f_title = font(38, True)
d.text((W // 2, 70 * SS), "四桩方格 · 高度 4 等高圈（高桩对角，中间不画叉）",
       font=f_title, fill=C_TEXT, anchor="mm")
f_info = font(23)
lines = [
    "桩高：右近(1,0)=8、左远(0,1)=8；左近(0,0)=0、右远(1,1)=0。画圈高度停在 4。",
    "每圈面积 0.5000，两圈合计 1.0000（两个数相加，不补正中）；每条折线长 2.8284，两条合计 5.6568。",
    "两圈无共用折点，正中 (1.0000, 1.0000) 不落在任何折线上；穿过正中的直线已撤除，正中空心留空。",
    "浅灰点线仅为 x=1、y=1 坐标参考；高、低两条对角线均未画出，环内不填实、折点不靠拢。",
]
y0 = 1620 * SS
for i, ln in enumerate(lines):
    d.text((W // 2, y0 + i * 44 * SS), ln, font=f_info, fill=C_TEXT, anchor="mm")

out = "/workspace/plot/output/piles.png"
img.resize((W // SS, H // SS), Image.LANCZOS).save(out)
print("saved", out, img.size, "->", (W // SS, H // SS))
