"""Texturas raster para Perpetuo (v2): veta fina de pino/nogal, testa con anillos, latón cepillado, papel.
Se calibró contra una foto de cubos de pino: veta casi recta, muchas líneas paralelas, bajo contraste."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, zoom, map_coordinates

import os
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "textures")


def noise(h, w, sy, sx, seed, octaves=1, persistence=0.5):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cy, cx = max(sy / 2 ** o, 0.6), max(sx / 2 ** o, 0.6)
        gh, gw = int(np.ceil(h / cy)) + 3, int(np.ceil(w / cx)) + 3
        g = r.random((gh, gw)).astype(np.float32)
        z = zoom(g, (h / (gh - 3) * 1.0, w / (gw - 3) * 1.0), order=3, mode="reflect")
        z = z[:h, :w]
        if z.shape != (h, w):
            z = np.pad(z, ((0, h - z.shape[0]), (0, w - z.shape[1])), mode="edge")
        out += z * amp
        tot += amp
        amp *= persistence
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix3(c0, c1, t):
    c0, c1 = np.array(c0, np.float32), np.array(c1, np.float32)
    return c0[None, None, :] * (1 - t[..., None]) + c1[None, None, :] * t[..., None]


def noise1d(n, scale, seed):
    r = np.random.default_rng(seed)
    g = r.random(int(np.ceil(n / scale)) + 4).astype(np.float32)
    x = np.arange(n) / scale
    return np.interp(x, np.arange(len(g)), g)


def ring_phase(coord, spacing_px, seed, irregular=0.55):
    """coord: matriz de posición transversal (px). Devuelve fase 0..1 con anillos de ancho irregular."""
    n = int(np.ceil(coord.max())) + 4
    k = 1.0 + (noise1d(n + 8, spacing_px * 3.0, seed) - 0.5) * 2 * irregular   # ancho relativo
    k = np.clip(k, 0.35, 2.2)
    c = np.cumsum(1.0 / (spacing_px * k))
    idx = np.clip(coord, 0, len(c) - 1.001)
    return np.interp(idx.ravel(), np.arange(len(c)), c).reshape(coord.shape) % 1.0


def side_grain(w, h, seed, light, dark, line, spacing, warp_px, fib_gain, pore_gain, mot_gain, ring_gain, tint=None, tint_gain=0.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # deformación suave y limitada: líneas casi rectas con ondulación leve
    wy = (noise(h, w, h * 0.7, w * 0.9, seed + 1, 3) - 0.5) * 2 * warp_px
    wy += (noise(h, w, h * 0.12, w * 0.5, seed + 2, 2) - 0.5) * 2 * warp_px * 0.35
    coord = yy + wy - wy.min()
    ph = ring_phase(coord, spacing, seed + 3)
    ph = (ph + (noise(h, w, 2.0, w / 3.0, seed + 31, 2) - 0.5) * 0.10) % 1.0      # bordes de anillo irregulares
    fade = 0.45 + 1.1 * noise(h, w, spacing * 2.0, w / 2.2, seed + 32, 2)         # los anillos se atenúan y reaparecen
    # madera temprana: degradado suave; madera tardía: banda oscura fina con borde nítido
    late = smooth(ph, 0.58, 0.96) * (1 - smooth(ph, 0.965, 1.0))
    early = smooth(ph, 0.0, 0.58) * 0.25
    ring = np.clip((late * 0.85 + early) * fade, 0, 1)
    # fibras: rayas muy finas y largas (anisotropía fuerte), más marcadas en la madera tardía
    f1 = noise(h, w, 0.9, w / 2.2, seed + 4, 1)
    f2 = noise(h, w, 2.1, w / 5.0, seed + 5, 1)
    f3 = noise(h, w, 0.6, w / 1.1, seed + 6, 1)
    fib = (f1 - 0.5) * 0.50 + (f2 - 0.5) * 0.35 + (f3 - 0.5) * 0.30
    fib *= (0.55 + 0.9 * late)
    # poros: trazos oscuros cortos y finos
    pr = noise(h, w, 0.8, 14.0, seed + 7, 1)
    pores = smooth(pr, 0.84, 0.98)
    # manchas de color lentas
    mot = noise(h, w, h * 0.6, w * 0.6, seed + 8, 3)
    mot2 = noise(h, w, h * 0.08, w * 0.7, seed + 9, 2)
    # grano fino: rayitas de 1 px a lo largo de la fibra + sal y pimienta suave
    r0 = np.random.default_rng(seed + 40)
    micro = gaussian_filter(r0.standard_normal((h, w)).astype(np.float32), (0.45, 7.0))
    micro = micro / (micro.std() + 1e-6) * 0.085
    speck = gaussian_filter(r0.standard_normal((h, w)).astype(np.float32), (0.5, 0.5))
    speck = speck / (speck.std() + 1e-6) * 0.03
    # manchas alargadas a lo largo de la veta (resina, tono rosado/anaranjado)
    along = noise(h, w, h * 0.10, w * 0.9, seed + 41, 3)
    val = 0.30 + ring * ring_gain + fib * fib_gain + (mot - 0.5) * mot_gain + (mot2 - 0.5) * mot_gain * 0.8 \
        + (along - 0.5) * mot_gain * 0.9 + micro + speck - pores * pore_gain
    val = np.clip(val, 0, 1)
    img = mix3(light, dark, val)
    # tono de los anillos tardíos (más anaranjado/rojizo)
    img = img * (1 - late[..., None] * 0.35) + np.array(line, np.float32)[None, None, :] * late[..., None] * 0.35
    if tint is not None:
        tn = noise(h, w, h * 0.3, w * 0.5, seed + 10, 2)
        img = img * (1 - tint_gain * tn[..., None]) + np.array(tint, np.float32)[None, None, :] * tint_gain * tn[..., None]
    return np.clip(img, 0, 255)


def end_grain(size, seed, light, dark, line, spacing, cx=0.46, cy=0.54):
    h = w = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ang = np.arctan2(yy - cy * h, xx - cx * w)
    r = np.sqrt(((xx - cx * w) * 1.0) ** 2 + ((yy - cy * h) * 0.94) ** 2)
    # radio deformado por el ángulo y por ruido: anillos casi circulares, algo irregulares
    th = np.mod((ang + np.pi) / (2 * np.pi), 1.0)
    def periodic(n, scale, sd):
        """Ruido 1D que enlaza exactamente el final con el principio (sin costura al dar la vuelta)."""
        K = max(3, int(n / scale))
        g = np.random.default_rng(sd).random(K).astype(np.float32)
        g = np.append(g, g[0])
        x = np.arange(n) * K / n
        i = np.floor(x).astype(int)
        f = x - i
        f = f * f * (3 - 2 * f)
        return g[i] * (1 - f) + g[i + 1] * f
    wob = periodic(720, 40, seed + 1)
    wob2 = periodic(720, 9, seed + 2)
    ti = np.clip((th * 719).astype(int), 0, 719)
    ramp = smooth(r / (spacing * 7.0), 0.0, 1.0)         # cerca del corazón los anillos son casi redondos
    r = r + ((wob[ti] - 0.5) * spacing * 3.2 + (wob2[ti] - 0.5) * spacing * 0.9) * ramp
    r = r + (noise(h, w, 50, 50, seed + 3, 2) - 0.5) * spacing * 1.6
    ph = ring_phase(r, spacing, seed + 4, 0.5)
    late = smooth(ph, 0.55, 0.95) * (1 - smooth(ph, 0.96, 1.0))
    # fibras radiales (radios): rayas en función del ángulo
    rad = periodic(2160, 3.0, seed + 5)[np.clip((th * 2159).astype(int), 0, 2159)]
    rad2 = periodic(720, 1.4, seed + 6)[ti]
    fine = noise(h, w, 1.0, 1.0, seed + 7, 1)
    mot = noise(h, w, h * 0.5, w * 0.5, seed + 8, 3)
    val = 0.30 + late * 0.62 + (rad - 0.5) * 0.12 + (rad2 - 0.5) * 0.08 + (fine - 0.5) * 0.10 + (mot - 0.5) * 0.18
    val = np.clip(val, 0, 1)
    img = mix3(light, dark, val)
    img = img * (1 - late[..., None] * 0.30) + np.array(line, np.float32)[None, None, :] * late[..., None] * 0.30
    return np.clip(img, 0, 255)


def save(a, name, q=88, sharpen=(1.0, 55, 2)):
    im = Image.fromarray(a.astype(np.uint8), "RGB")
    if sharpen:
        im = im.filter(ImageFilter.UnsharpMask(radius=sharpen[0], percent=sharpen[1], threshold=sharpen[2]))
    im.save(f"{OUT}/{name}", quality=q, optimize=True, progressive=True)
    print(name, im.size)


# PINO (bloques y rodillos): amarillo pálido, veta fina, bajo contraste
pino = side_grain(1024, 1024, 101, light=(250, 239, 218), dark=(229, 198, 160), line=(226, 160, 108),
                  spacing=21, warp_px=34, fib_gain=0.95, pore_gain=0.20, mot_gain=0.50, ring_gain=0.42,
                  tint=(236, 176, 130), tint_gain=0.30)
save(pino, "pino.jpg", 86)

# TESTA del pino (cara de punta): anillos concéntricos
testa = end_grain(1024, 202, light=(248, 234, 208), dark=(226, 190, 148), line=(214, 150, 98), spacing=15)
save(testa, "testa.jpg", 86)

# NOGAL (base): marrón oscuro con tono violáceo, veta fina y poros marcados
nogal = side_grain(1400, 900, 303, light=(126, 86, 58), dark=(46, 27, 16), line=(36, 20, 12),
                   spacing=26, warp_px=60, fib_gain=0.95, pore_gain=0.55, mot_gain=0.42, ring_gain=0.36,
                   tint=(84, 52, 72), tint_gain=0.22)
save(nogal, "nogal.jpg", 86)

# MESA de fondo: nogal muy oscuro y apagado
mesa = side_grain(1400, 1400, 404, light=(86, 58, 40), dark=(24, 13, 8), line=(20, 11, 7),
                  spacing=34, warp_px=90, fib_gain=0.9, pore_gain=0.50, mot_gain=0.45, ring_gain=0.32,
                  tint=(60, 38, 52), tint_gain=0.2)
save(mesa, "mesa.jpg", 80)

# LATÓN cepillado
H, W = 512, 1024
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
bands = np.sin((xx / W) * 2.2 * np.pi + 0.6) * 0.5 + 0.5
streak = noise(H, W, 0.7, W / 1.2, 5, 2)
streak2 = noise(H, W, 1.6, W / 4, 6, 1)
t = np.clip(0.38 + 0.30 * bands + (streak - 0.5) * 0.30 + (streak2 - 0.5) * 0.20, 0, 1)
save(mix3((120, 84, 28), (255, 226, 140), t), "laton.jpg", 85, sharpen=None)

# PAPEL con fibras
H, W = 700, 700
base = np.ones((H, W, 3), np.float32) * np.array([245, 236, 214], np.float32)
fib = (noise(H, W, 0.8, 3.0, 8, 1) - 0.5) * 12
fib2 = (noise(H, W, 6.0, 0.9, 9, 1) - 0.5) * 10
cloud = (noise(H, W, 180, 180, 10, 3) - 0.5) * 16
spk = (noise(H, W, 0.7, 0.7, 12, 1) > 0.985).astype(np.float32) * -28
save(base + (fib + fib2 + cloud)[..., None] * np.array([1.0, 1.0, 1.1], np.float32) + spk[..., None] * 0.55 * np.array([0.8, 1.0, 1.7], np.float32), "papel.jpg", 82, sharpen=None)
