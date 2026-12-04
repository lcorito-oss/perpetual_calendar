"""Madera con figura (tipo parota/nogal veteado): vetas doradas con ondas oscuras, fibras y poros."""
import numpy as np
from scipy.ndimage import gaussian_filter, zoom
from texturas_base import noise, smooth, mix3

def figured(w, h, seed, c_light, c_mid, c_dark, freq=9.0, warp=0.55, contrast=1.0, swirl=1.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    # dominio deformado en capas: da las ondas amplias y los remolinos de la parota
    w1 = (noise(h, w, h * 0.9, w * 0.9, seed + 1, 3) - 0.5)
    w2 = (noise(h, w, h * 0.25, w * 0.45, seed + 2, 3) - 0.5)
    w3 = (noise(h, w, h * 0.06, w * 0.20, seed + 3, 2) - 0.5)
    irr = np.cumsum(0.65 + 0.7 * noise(h, w, h * 0.10, w * 2.0, seed + 15, 2), axis=0) / h   # ancho de banda irregular
    s = irr * freq + (w1 * 1.6 * warp + w2 * 0.9 * warp * swirl + w3 * 0.35 * warp * swirl) * freq * 0.5
    s += 0.30 * np.sin(u * 6.28 * 0.9 + w1 * 4) * warp
    band = 0.5 + 0.5 * np.sin(s * 2 * np.pi)
    band = smooth(band, 0.05, 0.95) ** 1.35
    sharp = np.abs(np.sin(s * np.pi))             # líneas finas oscuras entre bandas
    lines = smooth(1 - sharp, 0.80, 1.0)
    # figura: manchas oscuras alargadas
    fig = noise(h, w, h * 0.045, w * 1.3, seed + 4, 2)
    fig = smooth(fig, 0.50, 0.92)
    fig2 = smooth(noise(h, w, h * 0.012, w * 0.8, seed + 14, 2), 0.62, 0.95) * 0.7
    # fibras y poros
    r0 = np.random.default_rng(seed + 5)
    micro = gaussian_filter(r0.standard_normal((h, w)).astype(np.float32), (0.55, 3.2))
    micro = micro / (micro.std() + 1e-6) * 0.05
    f1 = (noise(h, w, 0.9, w / 2.5, seed + 6, 1) - 0.5) * 0.28
    pores = smooth(noise(h, w, 0.8, 16.0, seed + 7, 1), 0.86, 0.99) * 0.32
    tone = np.clip(0.20 + band * 0.52 + (fig * 0.34 + fig2 * 0.26) * swirl + lines * 0.16 + f1 + micro - pores, 0, 1)
    tone = np.clip(0.5 + (tone - 0.5) * contrast, 0, 1)
    # rampa de tres colores: claro -> medio -> oscuro
    t1 = smooth(tone, 0.0, 0.5)[..., None]; t2 = smooth(tone, 0.5, 1.0)[..., None]
    c0, c1, c2 = (np.array(c, np.float32)[None, None, :] for c in (c_light, c_mid, c_dark))
    img = c0 * (1 - t1) + c1 * t1
    img = img * (1 - t2) + c2 * t2
    sheen = gaussian_filter(noise(h, w, 3, w / 3, seed + 8, 1) - 0.5, (0.6, 9)) * 14
    return np.clip(img + sheen[..., None], 0, 255)
