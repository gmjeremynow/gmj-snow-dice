"""Paint per-face images for GM Jeremy's Snow Dice.

Winter night look: each face fades from deep navy at the top to icy blue at
the bottom, with falling snow and a few twinkles, a frosted double bezel and a
large frosted snowflake (six different designs) behind a centred white number
with a navy outline. The highest face of each die shows a full-color snowman
instead of the number.

Face layout uses the standard Dice So Nice! meshes (tools/dsn-meshes.json).
Run from the module root:  python3 tools/build_faces.py .
"""
import json, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
HERE = os.path.dirname(os.path.abspath(__file__))
MESHES = json.load(open(os.path.join(HERE, "dsn-meshes.json")))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
T, SS = 256, 3
W = T * SS

TOP, BOTTOM = np.array([14, 30, 74.0]), np.array([92, 156, 214.0])
SNOW, NAVY = (255, 255, 255), (10, 22, 56)
FROST = np.array([236, 246, 255.0])
COAL, CARROT, SCARF, SCARF2, HATBAND, STICK = (24, 24, 30), (240, 120, 30), (200, 30, 44), (240, 236, 230), (200, 30, 44), (110, 70, 40)

LABELS = {
    "d6":   [str(i) for i in range(1, 7)],
    "d8":   [str(i) for i in range(1, 9)],
    "d10":  [str(i) for i in range(1, 10)] + ["0"],
    "d12":  [str(i) for i in range(1, 13)],
    "d20":  [str(i) for i in range(1, 21)],
    "d100": ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"],
}
SNOWMAN = {"d6": "6", "d8": "8", "d10": "0", "d12": "12", "d20": "20", "d100": "00"}
MESH_OF = {"d100": "d10"}
DOTTED = {"d8", "d10", "d12", "d20"}


# ---------------- snowflakes (drawn as 255 on an L mask) ----------------
# Each design: arm width, list of (position along arm, branch length, branch angle),
# tip style, center style.
FLAKES = [
    dict(w=0.08, br=[(0.4, 0.3, 50), (0.68, 0.2, 50)], tip="dot", center="hex"),
    dict(w=0.07, br=[(0.3, 0.18, 60), (0.52, 0.28, 60), (0.75, 0.15, 60)], tip="arrow", center="ring"),
    dict(w=0.1, br=[(0.55, 0.32, 40)], tip="plate", center="star"),
    dict(w=0.06, br=[(0.25, 0.14, 45), (0.45, 0.22, 45), (0.65, 0.22, 45), (0.82, 0.12, 45)], tip="dot", center="hex"),
    dict(w=0.09, br=[(0.5, 0.36, 65)], tip="fork", center="ring"),
    dict(w=0.075, br=[(0.35, 0.24, 35), (0.7, 0.24, 35)], tip="plate", center="dots"),
]

def flake(d, cx, cy, A, spec):
    w = max(2, int(spec["w"] * A))
    for i in range(6):
        a = i * math.pi / 3 - math.pi / 2
        ux, uy = math.cos(a), math.sin(a)
        d.line([(cx, cy), (cx + ux * A * 0.92, cy + uy * A * 0.92)], fill=255, width=w)
        for t, L, ang in spec["br"]:
            px, py = cx + ux * A * t, cy + uy * A * t
            for s in (-1, 1):
                b = a + s * math.radians(ang)
                d.line([(px, py), (px + math.cos(b) * A * L, py + math.sin(b) * A * L)], fill=255, width=max(2, int(w * 0.8)))
        tx, ty = cx + ux * A * 0.92, cy + uy * A * 0.92
        if spec["tip"] == "dot":
            r = A * 0.07; d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=255)
        elif spec["tip"] == "arrow":
            for s in (-1, 1):
                b = a + math.pi + s * 0.6
                d.line([(tx, ty), (tx + math.cos(b) * A * 0.14, ty + math.sin(b) * A * 0.14)], fill=255, width=w)
        elif spec["tip"] == "plate":
            r = A * 0.1
            d.polygon([(tx + math.cos(a + k * math.pi / 3) * r, ty + math.sin(a + k * math.pi / 3) * r) for k in range(6)], fill=255)
        elif spec["tip"] == "fork":
            for s in (-1, 1):
                b = a + s * 0.45
                d.line([(tx, ty), (tx + math.cos(b) * A * 0.13, ty + math.sin(b) * A * 0.13)], fill=255, width=w)
    c = spec["center"]
    if c == "hex":
        r = A * 0.2
        d.polygon([(cx + math.cos(k * math.pi / 3) * r, cy + math.sin(k * math.pi / 3) * r) for k in range(6)], fill=255)
    elif c == "ring":
        r = A * 0.2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=w)
    elif c == "star":
        pts = []
        for k in range(12):
            r = A * (0.24 if k % 2 == 0 else 0.11); a = k * math.pi / 6 - math.pi / 2
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.polygon(pts, fill=255)
    elif c == "dots":
        for k in range(6):
            a = k * math.pi / 3; r = A * 0.05
            x, y = cx + math.cos(a) * A * 0.16, cy + math.sin(a) * A * 0.16
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)


# ---------------- full-color snowman ----------------
def snowman(dr, cx, cy, A):
    o = max(3, int(A * 0.035))
    E = lambda x, y, rx, ry: [cx + (x - rx) * A, cy + (y - ry) * A, cx + (x + rx) * A, cy + (y + ry) * A]
    P = lambda x, y: (cx + x * A, cy + y * A)
    # stick arms behind the body
    for s in (-1, 1):
        dr.line([P(s * 0.3, 0.38), P(s * 0.78, 0.12)], fill=STICK, width=int(o * 1.6))
        dr.line([P(s * 0.62, 0.21), P(s * 0.72, 0.02)], fill=STICK, width=int(o * 1.2))
        dr.line([P(s * 0.66, 0.19), P(s * 0.86, 0.18)], fill=STICK, width=int(o * 1.2))
    # body and head, with a soft blue shadow side
    for x, y, r in ((0, 0.52, 0.46), (0, -0.08, 0.32)):
        dr.ellipse(E(x, y, r, r), fill=SNOW, outline=NAVY, width=o)
        dr.chord(E(x + r * 0.12, y + r * 0.08, r * 0.86, r * 0.86), 300, 120, fill=(214, 230, 246))
        dr.ellipse(E(x, y, r, r), outline=NAVY, width=o)
    for y in (0.36, 0.55, 0.74):  # coal buttons
        dr.ellipse(E(0, y, 0.05, 0.05), fill=COAL)
    # scarf
    dr.rounded_rectangle([cx - 0.3 * A, cy + 0.17 * A, cx + 0.3 * A, cy + 0.29 * A], radius=int(0.05 * A), fill=SCARF, outline=NAVY, width=max(2, o // 2))
    dr.polygon([P(0.12, 0.25), P(0.26, 0.25), P(0.3, 0.55), P(0.16, 0.55)], fill=SCARF, outline=NAVY)
    for y in (0.34, 0.44):
        dr.line([P(0.15, y), P(0.29, y)], fill=SCARF2, width=max(2, o // 2))
    # face
    for s in (-1, 1):
        dr.ellipse(E(s * 0.11, -0.14, 0.04, 0.045), fill=COAL)
    dr.polygon([P(-0.02, -0.07), P(0.3, -0.02), P(-0.02, 0.0)], fill=CARROT, outline=NAVY)
    for i in range(5):
        t = (i - 2) / 2
        dr.ellipse(E(t * 0.13, 0.07 + 0.03 * (1 - t * t), 0.022, 0.022), fill=COAL)
    # top hat
    dr.rounded_rectangle([cx - 0.36 * A, cy - 0.38 * A, cx + 0.36 * A, cy - 0.3 * A], radius=int(0.03 * A), fill=COAL, outline=NAVY, width=max(2, o // 2))
    dr.rectangle([cx - 0.22 * A, cy - 0.74 * A, cx + 0.22 * A, cy - 0.36 * A], fill=COAL, outline=NAVY, width=max(2, o // 2))
    dr.rectangle([cx - 0.22 * A, cy - 0.46 * A, cx + 0.22 * A, cy - 0.38 * A], fill=HATBAND)


# ---------------- helpers ----------------
def frost_layer(img, mask, alpha):
    a = np.asarray(mask, float) / 255 * alpha
    base = np.asarray(img, float)
    return Image.fromarray((base * (1 - a[..., None]) + FROST * a[..., None]).astype(np.uint8))

def background(rng, cx, cy, top_y=0, bottom_y=W):
    ys, xs = np.mgrid[0:W, 0:W]
    g = np.clip((ys - top_y) / max(1.0, bottom_y - top_y), 0, 1)[..., None]
    arr = TOP * (1 - g) + BOTTOM * g
    glow = np.clip(1.15 - np.hypot(xs - cx, ys - cy) / W * 0.5, 0.95, 1.15)[..., None]
    arr = np.clip(arr * glow, 0, 255)
    img = Image.fromarray(arr.astype(np.uint8))
    dr = ImageDraw.Draw(img)
    # falling snow: soft dots of several sizes
    for _ in range(160):
        x, y = rng.uniform(0, W), rng.uniform(0, W)
        r = rng.choice([1.2, 1.8, 2.6, 3.6]) * SS
        v = int(rng.uniform(190, 255))
        dr.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, 255))
    # fine frost sparkle
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, W)
        dr.point((x, y), fill=(230, 242, 255))
    for _ in range(6):  # twinkles
        x, y, s = rng.uniform(0, W), rng.uniform(0, W), rng.uniform(W * 0.012, W * 0.024)
        dr.polygon([(x, y - s), (x + s * 0.22, y - s * 0.22), (x + s, y), (x + s * 0.22, y + s * 0.22),
                    (x, y + s), (x - s * 0.22, y + s * 0.22), (x - s, y), (x - s * 0.22, y - s * 0.22)], fill=SNOW)
    return img

def bezel(img, px, py, cx, cy):
    dr = ImageDraw.Draw(img)
    pts = np.c_[px, py]; pts = pts[np.argsort(np.arctan2(pts[:, 1] - cy, pts[:, 0] - cx))]
    w = max(3, int(W * 0.011))
    for k, col, ww in ((0.95, NAVY, w * 2), (0.95, (232, 244, 255), w), (0.89, (190, 216, 240), max(2, w // 2))):
        ring = [((x - cx) * k + cx, (y - cy) * k + cy) for x, y in pts]
        dr.line(ring + [ring[0]], fill=col, width=ww, joint="curve")

def number(img, x, y, text, size):
    f = ImageFont.truetype(FONT, int(size))
    ImageDraw.Draw(img).text((x, y), text, font=f, fill=SNOW, anchor="mm",
                             stroke_width=max(4, int(size * 0.11)), stroke_fill=NAVY)

def layout(n, mesh):
    edge = 1 if mesh == "d10" else 2
    total = n + edge; per = math.ceil(math.sqrt(total))
    ts = 2 ** math.ceil(math.log2(math.sqrt(total) * 256))
    return edge, per, 256 / ts

def centroid(px, py, cx, cy):
    hp = np.c_[px, py]; hp = hp[np.argsort(np.arctan2(hp[:, 1] - cy, hp[:, 0] - cx))]
    x0, y0 = hp[:, 0], hp[:, 1]; x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    cr = x0 * y1 - x1 * y0; A = cr.sum() / 2
    return float(((x0 + x1) * cr).sum() / (6 * A)), float(((y0 + y1) * cr).sum() / (6 * A)), hp

def inradius(hp, cx, cy):
    best = 1e9
    for i in range(len(hp)):
        a, b = hp[i], hp[(i + 1) % len(hp)]
        e = b - a; n = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        best = min(best, abs((np.array([cx, cy]) - a) @ n))
    return float(best)


def build(die, seed):
    mesh = MESH_OF.get(die, die); m = MESHES[mesh]
    uv = np.array(m["uv"]).reshape(-1, 2)
    labels = LABELS[die]; edge, per, tuv = layout(len(labels), mesh)
    rng = random.Random(seed)
    faces = {}
    for tri in m["tris"]:
        c = uv[tri].mean(0); col, row = int(c[0] // tuv), int(c[1] // tuv); k = row * per + col
        if k >= edge: faces.setdefault(k, set()).update(tri)
    os.makedirs(f"{OUT}/faces/{die}", exist_ok=True)
    offset = rng.randrange(len(FLAKES))
    for k, vids in sorted(faces.items()):
        vids = sorted(vids); col, row = k % per, k // per
        px = (uv[vids, 0] - col * tuv) / tuv * W; py = (uv[vids, 1] - row * tuv) / tuv * W
        cx, cy, hp = centroid(px, py, float(px.mean()), float(py.mean()))
        rin = inradius(hp, cx, cy)
        r = float(np.min(np.linalg.norm(np.c_[px, py] - [cx, cy], axis=1)))
        j = k - edge; label = labels[j]
        img = background(rng, cx, cy, float(py.min()), float(py.max()))
        if label == SNOWMAN[die]:
            bezel(img, px, py, cx, cy)
            snowman(ImageDraw.Draw(img), cx, cy + rin * 0.02, rin * 0.92)
        else:
            mask = Image.new("L", (W, W), 0)
            flake(ImageDraw.Draw(mask), cx, cy, r * 0.66, FLAKES[(j + offset) % len(FLAKES)])
            img = frost_layer(img, mask, 0.5)
            bezel(img, px, py, cx, cy)
            text = label + ("." if die in DOTTED and label in ("6", "9") else "")
            size = r * (0.6 if len(label) == 1 else 0.46) * (1.2 if mesh == "d10" else 1.0)
            number(img, cx, cy, text, size)
        img.resize((T, T), Image.LANCZOS).save(f"{OUT}/faces/{die}/{label}.png")
    return len(faces)


def d4_texture():
    rng = random.Random(1225)
    img = background(rng, W * 0.5, W * 0.57, W * 0.15, W * 0.85)
    mask = Image.new("L", (W, W), 0)
    flake(ImageDraw.Draw(mask), W * 0.5, W * 0.57, W * 0.16, FLAKES[0])
    img = frost_layer(img, mask, 0.8)
    os.makedirs(f"{OUT}/textures", exist_ok=True)
    img.resize((512, 512), Image.LANCZOS).save(f"{OUT}/textures/d4-pattern.png")


if __name__ == "__main__":
    for i, die in enumerate(LABELS):
        print(die, build(die, 2512 + i * 7), "faces")
    d4_texture()
