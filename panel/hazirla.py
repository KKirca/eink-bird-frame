"""Dithering öncesi: sayfayı panele oturtma ve soluk tüyleri koyulaştırma.

`_cizgiler`, `_ulas`, `koyulastir` ve `yesil_mi` fugleramme'den uyarlandı
(src/fugleramme/render/dither.py ve paper.py, main, 24 Aralık 2026).
MIT License, Copyright (c) 2026 Arne Giacomo Munthe-Kaas.
Sabitler onun gerçek panelde gözle ayarladığı değerler; burada değiştirilmedi.
"""

import numpy as np
from PIL import Image, ImageFilter

KAGIT = (233, 225, 202)  # fugleramme'nin panel kâğıdı


def olcekle(resim: Image.Image, boyut: tuple[int, int]) -> Image.Image:
    """Oranı bozmadan sığdırır, kalanı kâğıt rengiyle doldurur.

    Kırpma yerine boşluk: kırpma bir kuşun kuyruğunu ya da adını kesebilir, kâğıt rengi
    kenar ise paspartuya karışır. fugleramme sayfayı zaten panel boyutunda dizdiği için
    normalde burada hiçbir şey değişmez.
    """
    resim = resim.convert("RGB")
    if resim.size == boyut:
        return resim
    oran = min(boyut[0] / resim.width, boyut[1] / resim.height)
    yeni = (max(1, round(resim.width * oran)), max(1, round(resim.height * oran)))
    sayfa = Image.new("RGB", boyut, KAGIT)
    kucuk = resim.resize(yeni, Image.Resampling.LANCZOS)
    sayfa.paste(kucuk, ((boyut[0] - yeni[0]) // 2, (boyut[1] - yeni[1]) // 2))
    return sayfa


def _bulanik(gri: np.ndarray, sigma: float) -> np.ndarray:
    return np.asarray(Image.fromarray(gri).filter(ImageFilter.GaussianBlur(sigma)))


def _cizgiler(rgb: np.ndarray, kagit: np.ndarray) -> np.ndarray:
    """Beyaz tüylerdeki soluk çizgileri derinleştirir; yoksa beyaz kuş kâğıtta kaybolur."""
    kisa = min(rgb.shape[:2])
    olcek = kisa / 1200
    kazanc = np.interp(kisa, (480, 1200), (5, 3))
    fark = rgb - kagit
    uzak = (fark**2).sum(axis=2)
    gri = np.rint(fark.sum(axis=2) / 3 + kagit.mean()).astype(np.uint8)
    soluk = (255 * ((uzak > 4) & (fark.min(axis=2) >= -20))).astype(np.uint8)
    cevre = _bulanik(gri, 6 * olcek)
    cogunluk = (255 * (_bulanik(soluk, 6 * olcek) > 0.6 * 255)).astype(np.uint8)
    yakin = _bulanik(cogunluk, 8 * olcek)
    ton = gri.astype(float)
    derinlik = np.minimum(kazanc * np.maximum(cevre - ton, 0), 60)
    silik = np.clip((45 + ton - kagit.mean()) / 25, 0, 1)
    dusus = np.rint(derinlik * np.minimum(yakin * (4 / 255), 1) * silik * (uzak > 1.5**2))
    return np.maximum(rgb - dusus[..., None], 0)


def _ulas(tohum: np.ndarray, izinli: np.ndarray, adim: int) -> np.ndarray:
    """Tohumdan başlayıp izinli piksellerde 4 komşulukla en fazla `adim` kadar yayılır."""
    ulasilan = tohum.copy()
    for _ in range(adim):
        komsu = np.zeros_like(ulasilan)
        komsu[1:] |= ulasilan[:-1]
        komsu[:-1] |= ulasilan[1:]
        komsu[:, 1:] |= ulasilan[:, :-1]
        komsu[:, :-1] |= ulasilan[:, 1:]
        yeni = ulasilan | (komsu & izinli)
        if (yeni == ulasilan).all():
            break
        ulasilan = yeni
    return ulasilan & ~tohum


def koyulastir(resim: Image.Image) -> Image.Image:
    """Kuşları koyulaştırır; kâğıt ve kuşların çevresindeki hale tonunu korur."""
    kagit = np.array(KAGIT, float)
    rgb = _cizgiler(np.asarray(resim.convert("RGB")).astype(float), kagit)

    def guclendir(x: np.ndarray) -> np.ndarray:
        return 182 + (x * np.array([0.887, 0.906, 0.950]) - 182) * 1.15

    uzaklik = np.sqrt(((rgb - kagit) ** 2).sum(axis=2))
    hale = _ulas(uzaklik <= 1, uzaklik <= 12, 32)
    koru = np.maximum(np.exp(-uzaklik / 4), hale)
    sonuc = guclendir(rgb) + koru[..., None] * (kagit - guclendir(kagit))
    return Image.fromarray(np.clip(np.rint(sonuc), 0, 255).astype(np.uint8))


def yesil_mi(resim: Image.Image) -> np.ndarray:
    """Belirgin yeşil pikseller: sarı-yeşilden camgöbeğine, yeterince doygun ve parlak."""
    h, s, v = np.moveaxis(np.asarray(resim.convert("HSV")), -1, 0)
    return (h >= 36) & (h <= 120) & (s >= 97) & (v >= 31)
