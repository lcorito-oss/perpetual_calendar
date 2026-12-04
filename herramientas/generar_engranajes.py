"""Engranajes de madera y latón para Perpetuo (máquina de Da Vinci).
Cada engranaje es una imagen WebP con transparencia, renderizada con madera real (textura raster),
dientes, ventanas entre radios, bordes biselados y números grabados. La luz direccional la pone la
página (fija), así que el sombreado horneado es simétrico y los engranajes pueden girar."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, distance_transform_edt

sys.path.insert(0, HERE)
from madera_figurada import figured
from texturas_base import noise, smooth

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "maquina")
os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(ROOT, "fonts", "Cardo-Bold.ttf")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# ---------------- maderas ----------------
def sharpen(a):
    return np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 60, 2))).astype(np.float32)

print("maderas...")
WOOD_L = sharpen(figured(1500, 1500, 11, (240, 180, 102), (184, 110, 50), (84, 42, 18), freq=17.0, warp=0.26, swirl=0.5))
WOOD_D = sharpen(figured(1500, 1500, 29, (150, 88, 46), (100, 55, 28), (38, 18, 9), freq=15.0, warp=0.25, swirl=0.45, contrast=1.05))
WOOD_M = sharpen(figured(1500, 1500, 47, (214, 152, 84), (158, 92, 42), (66, 32, 13), freq=19.0, warp=0.28, swirl=0.5))
BRASS = np.asarray(Image.open(os.path.join(ROOT, "textures", "laton.jpg")).convert("RGB").resize((1500, 750))).astype(np.float32)
BRASS = np.vstack([BRASS, BRASS[::-1]])


def crop(tex, w, h, ox, oy):
    th, tw = tex.shape[:2]
    ox, oy = ox % max(1, tw - w), oy % max(1, th - h)
    return tex[oy:oy + h, ox:ox + w]


# ---------------- forma del engranaje ----------------
def grid(w, h, cx, cy):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    return np.hypot(dx, dy), np.arctan2(dx, -dy)       # radio y ángulo desde arriba, en sentido horario


def teeth_radius(th, T, r_root, r_tip, d_tip=0.20, d_base=0.72):
    P = 2 * np.pi / T
    x = th / P
    d = np.abs(x - np.round(x)) * 2                    # 0 en el centro del diente, 1 en el hueco
    return r_tip - (r_tip - r_root) * smooth(d, d_tip, d_base)


def aa(v):                                              # borde suavizado de 1 px
    return np.clip(v + 0.5, 0, 1)


def gear_alpha(w, h, cx, cy, T, r_root, r_tip, hole=0, spokes=0, hub=0, rim=0, spoke_w=0, d_tip=0.20, d_base=0.72):
    r, th = grid(w, h, cx, cy)
    a = aa(teeth_radius(th, T, r_root, r_tip, d_tip, d_base) - r)
    if hole > 0:
        a *= aa(r - hole)
    if spokes:
        S = 2 * np.pi / spokes
        ang = np.abs(((th / S) - np.round(th / S))) * S          # distancia angular al radio más cercano
        spoke = aa(spoke_w / 2 - r * np.sin(ang))                 # 1 sobre el radio
        in_zone = aa(r - hub) * aa(rim - r)
        a *= 1 - in_zone * (1 - spoke)
    return a


def bevel(alpha, bev):
    d = distance_transform_edt(alpha > 0.5)
    h = smooth(d, 0, bev)
    return d, h


def shade(albedo, alpha, bev, rim_tint=(255, 226, 170), dark=0.60):
    d, h = bevel(alpha, bev)
    lum = dark + (1 - dark) * 1.12 * h
    rimlight = np.exp(-((d - 1.8) ** 2) / (2 * 1.4 ** 2)) * 0.22
    out = albedo * lum[..., None] + np.array(rim_tint, np.float32)[None, None, :] * rimlight[..., None] * 0.55
    # oscurece muy ligeramente el último píxel para separar del fondo
    out *= (0.80 + 0.20 * smooth(d, 0, 2.2))[..., None]
    return np.clip(out, 0, 255)


# ---------------- texto grabado ----------------
def labels_mask(w, h, cx, cy, labels, radius, size, font=FONT, stroke=0, step=None, start=0.0, flip_bottom=False):
    SS = 2
    img = Image.new("L", (w * SS, h * SS), 0)
    f = ImageFont.truetype(font, int(size * SS))
    n = len(labels)
    step = step if step is not None else 360.0 / n
    for i, t in enumerate(labels):
        ang = start + i * step
        tmp = Image.new("L", (int(size * SS * 4), int(size * SS * 2)), 0)
        dr = ImageDraw.Draw(tmp)
        bb = dr.textbbox((0, 0), t, font=f, stroke_width=stroke * SS)
        tw, thh = bb[2] - bb[0], bb[3] - bb[1]
        dr.text(((tmp.width - tw) / 2 - bb[0], (tmp.height - thh) / 2 - bb[1]), t, font=f, fill=255, stroke_width=stroke * SS, stroke_fill=255)
        tmp = tmp.rotate(-ang, resample=Image.BICUBIC, expand=True)
        px = cx * SS + radius * SS * np.sin(np.radians(ang)) - tmp.width / 2
        py = cy * SS - radius * SS * np.cos(np.radians(ang)) - tmp.height / 2
        img.paste(255, (int(round(px)), int(round(py))), tmp)
    img = img.resize((w, h), Image.LANCZOS)
    return np.asarray(img).astype(np.float32) / 255.0


def circle_line(w, h, cx, cy, radius, width=1.6):
    r, _ = grid(w, h, cx, cy)
    return np.clip(1 - np.abs(r - radius) / width, 0, 1)


def engrave(albedo, m, ink, strength=0.82):
    halo = np.clip(gaussian_filter(m, 2.4) * 1.6 - m * 0.9, 0, 1)
    out = albedo * (1 - 0.28 * halo[..., None])
    return out * (1 - strength * m[..., None]) + np.array(ink, np.float32)[None, None, :] * (strength * m[..., None])


def inlay(albedo, m, color):
    halo = np.clip(gaussian_filter(m, 2.2) * 1.8, 0, 1)
    out = albedo * (1 - 0.55 * halo[..., None])
    return out * (1 - m[..., None]) + np.array(color, np.float32)[None, None, :] * m[..., None]


def save_rgba(rgb, alpha, name, q=88):
    a = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a]), "RGBA")
    im.save(f"{OUT}/{name}", quality=q, method=6)
    print(name, im.size, os.path.getsize(f"{OUT}/{name}") // 1024, "KB")


def pad_of(tip):
    return int(np.ceil(tip)) + 10


def make_gear(name, tex, ox, oy, T, Rp, m, hole=0, spokes=0, hub=0, rim=0, spoke_w=0, bev=7, labels=None, ink=None, inlayc=None,
              label_r=0, label_size=0, label_stroke=0, lines=(), brass=False):
    tip, root = Rp + 0.95 * m, Rp - 1.25 * m
    pad = pad_of(tip)
    size = 2 * pad
    cx = cy = size / 2
    alpha = gear_alpha(size, size, cx, cy, T, root, tip, hole, spokes, hub, rim, spoke_w)
    albedo = crop(tex, size, size, ox, oy).copy()
    for lr, lw in lines:
        ln = circle_line(size, size, cx, cy, lr, lw)
        albedo = albedo * (1 - 0.45 * ln[..., None])
    if labels:
        mk = labels_mask(size, size, cx, cy, labels, label_r, label_size, stroke=label_stroke)
        albedo = inlay(albedo, mk, inlayc) if inlayc else engrave(albedo, mk, ink)
    rgb = shade(albedo, alpha, bev)
    save_rgba(rgb, alpha, name)
    return dict(name=name, size=size, tip=tip, root=root, Rp=Rp, T=T, pad=pad)


# ---------------- composición ----------------
M_RING = 14.1
M_DIAL = 14.27
specs = {}

# --- anillo del DÍA (T=62): números del 1 al 31 grabados en madera clara ---
Rp_ring = M_RING * 62 / 2
specs["dia"] = make_gear("dia.webp", WOOD_L, 120, 80, 62, Rp_ring, M_RING, hole=312, bev=9,
                         labels=[str(i) for i in range(1, 32)], ink=(62, 28, 10), label_r=366, label_size=62, label_stroke=0,
                         lines=((324, 1.8), (428, 1.8)))
# --- esferas del MES (12) y de la SEMANA (7): madera clara como el aro del día, letras grabadas oscuras ---
Rp_dial = M_DIAL * 30 / 2
MESES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
SEM = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
specs["mes"] = make_gear("mes.webp", WOOD_L, 300, 200, 30, Rp_dial, M_DIAL, bev=8,
                         labels=MESES, ink=(62, 28, 10), label_r=168, label_size=30, label_stroke=0,
                         lines=((196, 1.8), (96, 1.6)))
specs["sem"] = make_gear("sem.webp", WOOD_L, 700, 500, 30, Rp_dial, M_DIAL, bev=8,
                         labels=SEM, ink=(62, 28, 10), label_r=168, label_size=39, label_stroke=0,
                         lines=((196, 1.8), (96, 1.6)))
# --- piñones y engranajes intermedios ---
def Rp_t(T, m): return m * T / 2
specs["p1"] = make_gear("p1.webp", WOOD_M, 500, 100, 14, Rp_t(14, M_RING), M_RING, hole=16, spokes=5, hub=24, rim=Rp_t(14, M_RING) - 22, spoke_w=18, bev=5)
specs["p2"] = make_gear("p2.webp", BRASS, 100, 100, 11, Rp_t(11, M_RING), M_RING, hole=14, spokes=4, hub=20, rim=Rp_t(11, M_RING) - 20, spoke_w=15, bev=5)
specs["p3"] = make_gear("p3.webp", WOOD_L, 900, 300, 8, Rp_t(8, M_RING), M_RING, hole=12, bev=5)
specs["p4"] = make_gear("p4.webp", BRASS, 400, 40, 12, Rp_t(12, M_DIAL), M_DIAL, hole=14, spokes=4, hub=21, rim=Rp_t(12, M_DIAL) - 21, spoke_w=16, bev=5)
specs["p5"] = make_gear("p5.webp", WOOD_M, 760, 700, 12, Rp_t(12, M_DIAL), M_DIAL, hole=14, spokes=4, hub=21, rim=Rp_t(12, M_DIAL) - 21, spoke_w=16, bev=5)
specs["p6"] = make_gear("p6.webp", BRASS, 700, 250, 9, Rp_t(9, M_DIAL), M_DIAL, hole=12, bev=5)
specs["p7"] = make_gear("p7.webp", WOOD_L, 200, 900, 9, Rp_t(9, M_DIAL), M_DIAL, hole=12, bev=5)
specs["p8"] = make_gear("p8.webp", BRASS, 300, 500, 9, Rp_t(9, M_RING), M_RING, hole=12, bev=5)

# ---------------- piezas estáticas: tapa del eje, marco de lectura, bisel de la Luna ----------------
def static_piece(name, w, h, alpha, albedo, bev, dark=0.62):
    d = distance_transform_edt(alpha > 0.5)
    hmap = gaussian_filter(smooth(d, 0, bev), 0.8)
    gy, gx = np.gradient(hmap)
    light = np.clip(0.80 + (-(gx * 0.7 + gy * 0.7)) * 5.2, 0.45, 1.6)           # luz fija desde arriba a la izquierda
    lum = dark + (1 - dark) * hmap
    rgb = albedo * (lum * (0.65 + 0.55 * light / 1.0))[..., None]
    rim = np.exp(-((d - 1.5) ** 2) / (2 * 1.2 ** 2)) * 0.2
    rgb = rgb * (0.82 + 0.18 * smooth(d, 0, 2)[..., None]) + (255 * rim)[..., None] * 0.35
    save_rgba(rgb, alpha, name)


# tapa de eje: disco de latón con ranura
S = 96
r, th = grid(S, S, S / 2, S / 2)
alpha = aa(36 - r)
alb = crop(BRASS, S, S, 200, 90).copy()
slot = np.clip(1 - np.abs((np.mgrid[0:S, 0:S][1] - S / 2) * np.cos(0.5) + (np.mgrid[0:S, 0:S][0] - S / 2) * np.sin(0.5)) / 3.6, 0, 1) * aa(26 - r)
alb = alb * (1 - 0.7 * slot[..., None])
static_piece("tapa.webp", S, S, alpha, alb, 14, dark=0.55)

# marco de lectura: rectángulo de latón con ventana
W_, H_ = 150, 150
yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
def rrect(cx, cy, hw, hh, rad):
    qx, qy = np.abs(xx - cx) - (hw - rad), np.abs(yy - cy) - (hh - rad)
    return rad - (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0))
outer = aa(rrect(W_ / 2, H_ / 2, 66, 66, 14))
inner = aa(rrect(W_ / 2, H_ / 2, 50, 50, 8))
alpha = outer * (1 - inner)
alb = crop(BRASS, W_, H_, 100, 300).copy()
static_piece("marco.webp", W_, H_, alpha, alb, 8, dark=0.55)

# bisel de la Luna: anillo de latón (440, a juego con la Luna ampliada en index.html)
S2 = 440
r, th = grid(S2, S2, S2 / 2, S2 / 2)
alpha = aa(211 - r) * aa(r - 165)
alb = crop(BRASS, S2, S2, 50, 200).copy()
for k in range(24):                                   # remaches
    a = k * 2 * np.pi / 24
    cx_, cy_ = S2 / 2 + 188 * np.sin(a), S2 / 2 - 188 * np.cos(a)
    dot = aa(6.7 - np.hypot(np.mgrid[0:S2, 0:S2][1] - cx_, np.mgrid[0:S2, 0:S2][0] - cy_))
    alb = alb * (1 - 0.45 * dot[..., None])
static_piece("bisel.webp", S2, S2, alpha, alb, 16, dark=0.58)

# ---------------- tablero ----------------
BW, BH = 1060, 1600
board = figured(BW, BH, 77, (104, 60, 32), (64, 34, 17), (22, 11, 5), freq=14.0, warp=0.26, swirl=0.45, contrast=1.05)
board = sharpen(board)
yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
vig = 1 - 0.55 * smooth(np.hypot((xx - BW / 2) / (BW * 0.75), (yy - BH * 0.42) / (BH * 0.70)), 0.35, 1.0)
board = board * vig[..., None]
# ranura perimetral
def rr(cx, cy, hw, hh, rad):
    qx, qy = np.abs(xx - cx) - (hw - rad), np.abs(yy - cy) - (hh - rad)
    return rad - (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0))
groove = np.clip(1 - np.abs(rr(BW / 2, BH / 2, BW / 2 - 16, BH / 2 - 16, 26)) / 4.0, 0, 1)
board = board * (1 - 0.55 * groove[..., None]) + 255 * 0.05 * np.roll(groove, 2, axis=0)[..., None]
Image.fromarray(np.clip(board, 0, 255).astype(np.uint8)).save(f"{OUT}/tablero.jpg", quality=86, optimize=True, progressive=True)
print("tablero.jpg", os.path.getsize(f"{OUT}/tablero.jpg") // 1024, "KB")

json.dump(specs, open(f"{OUT}/specs.json", "w"), indent=1)
print("listo")
