"""Renk kuantalama: her piksele bir mürekkep, hata komşulara.

Floyd–Steinberg hatayı şöyle dağıtır (x: işlenen piksel):

            x    7/16
    3/16  5/16   1/16

Hata = istenen renk - seçilen mürekkebin HEDEF rengi. Hedef palet camdan uzaksa hata
yanlış hesaplanır ve yanlışlık bütün bölgeye yayılır.
"""

import numpy as np
from PIL import Image

from .hazirla import koyulastir, yesil_mi
from .profil import PanelProfili


def en_yakin(rgb: np.ndarray, palet) -> np.ndarray:
    """Dithering'siz kuantalama: RGB uzayında en yakın palet indeksi."""
    fark = rgb[..., None, :].astype(float) - np.asarray(palet, float)
    return (fark**2).sum(axis=-1).argmin(axis=-1).astype(np.uint8)


def floyd_steinberg(rgb: np.ndarray, palet) -> np.ndarray:
    """RGB dizisi (y, x, 3) -> palet indeksleri (y, x).

    Piksel piksel Python döngüsü yavaş. Bir piksel yalnızca solundaki ve üst satırdaki üç
    komşuyu bekler; x + 2y toplamı aynı olan pikseller birbirini beklemez, bu yüzden her
    böyle çapraz tek numpy işlemiyle yapılır. Sonuç sıralı döngüyle aynıdır (testte sınanıyor).
    """
    palet = np.asarray(palet, float)
    boy, en = rgb.shape[:2]
    # Kenar taşmaları için solda ve sağda birer sütun, altta bir satır dolgu.
    satir = en + 2
    is_alani = np.zeros((boy + 1, satir, 3))
    is_alani[:boy, 1:-1] = rgb
    is_alani = is_alani.reshape(-1, 3)
    sonuc = np.zeros((boy + 1) * satir, np.uint8)
    for t in range(en + 2 * (boy - 1)):
        y = np.arange(max(0, (t - en + 2) // 2), min(boy - 1, t // 2) + 1)
        yer = y * satir + (t - 2 * y) + 1
        # Kırpma: panelin üretemeyeceği renklerde hata sınırsız birikmesin.
        istenen = np.clip(is_alani[yer], 0, 255)
        secilen = ((istenen[:, None] - palet) ** 2).sum(axis=2).argmin(axis=1)
        sonuc[yer] = secilen
        hata = istenen - palet[secilen]
        is_alani[yer + satir + 1] += hata * (1 / 16)
        is_alani[yer + satir] += hata * (5 / 16)
        is_alani[yer + satir - 1] += hata * (3 / 16)
        is_alani[yer + 1] += hata * (7 / 16)
    return sonuc.reshape(boy + 1, satir)[:boy, 1:-1]


def dither(sayfa: Image.Image, profil: PanelProfili) -> np.ndarray:
    """Panel boyutundaki RGB sayfa -> mürekkep indeksleri.

    Yeşil mürekkep, hedef paletteki yeşilden çok daha koyu. Her yerde gerçek yeşile göre
    dither edilirse griler yeşile kayıyor, hiçbir yerde edilmezse yeşil kuşlar kahverengi
    çıkıyor. Bu yüzden sayfa iki kez işlenir, ikinci sonuç yalnızca yeşil piksellerde alınır.
    """
    if sayfa.size != profil.boyut:
        raise ValueError(f"sayfa {sayfa.size}, panel {profil.boyut}")
    hazir = koyulastir(sayfa)
    rgb = np.asarray(hazir)
    indeks = floyd_steinberg(rgb, profil.hedefler)
    yesil = yesil_mi(hazir)
    if yesil.any():
        indeks = np.where(yesil, floyd_steinberg(rgb, profil.yesil_hedefler), indeks)
    return indeks
