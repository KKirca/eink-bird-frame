import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from panel.arkauc import FileBackend, paketle
from panel.dither import dither, en_yakin, floyd_steinberg
from panel.hazirla import KAGIT, olcekle
from panel.profil import WAVESHARE_7IN3E as P

SB = [(0, 0, 0), (255, 255, 255)]


def sirali(rgb, palet):
    """Ders kitabındaki Floyd–Steinberg: piksel piksel, soldan sağa, yukarıdan aşağı."""
    palet = np.asarray(palet, float)
    boy, en = rgb.shape[:2]
    a = rgb.astype(float)
    sonuc = np.zeros((boy, en), np.uint8)
    for y in range(boy):
        for x in range(en):
            v = np.clip(a[y, x], 0, 255)
            i = ((v - palet) ** 2).sum(axis=1).argmin()
            sonuc[y, x] = i
            hata = v - palet[i]
            for dy, dx, pay in ((0, 1, 7), (1, -1, 3), (1, 0, 5), (1, 1, 1)):
                if y + dy < boy and 0 <= x + dx < en:
                    a[y + dy, x + dx] += hata * (pay / 16)
    return sonuc


@pytest.mark.parametrize("boyut", [(40, 61), (61, 40), (1, 9), (9, 1), (2, 2)])
def test_capraz_yontem_sirali_dongunun_aynisi(boyut):
    rgb = np.random.default_rng(7).integers(0, 256, (*boyut, 3), np.uint8)
    assert (floyd_steinberg(rgb, P.hedefler) == sirali(rgb, P.hedefler)).all()


def test_gri_rampada_yerel_ortalama_korunur():
    rampa = np.linspace(0, 255, 256).round().astype(np.uint8)
    rgb = np.repeat(np.tile(rampa, (128, 1))[..., None], 3, axis=2)
    parlak = floyd_steinberg(rgb, SB) * 255.0
    for x in range(16, 240, 16):
        assert abs(parlak[16:, x : x + 16].mean() - rampa[x : x + 16].mean()) < 5
    # Dithering'siz aynı rampa iki düz banda çöker.
    assert len(np.unique(en_yakin(rgb, SB)[:, :120])) == 1


def test_pillow_ile_ayni_murekkep_oranlari():
    """Pillow renk aramasını kabalaştırdığı için piksel piksel eşitlik beklenmez."""
    x, y = np.meshgrid(np.linspace(0, 255, 200), np.linspace(0, 255, 200))
    rgb = np.dstack([x, y, 255 - x]).astype(np.uint8)
    pal = Image.new("P", (1, 1))
    pal.putpalette([k for r in P.hedefler for k in r] + [0, 0, 0] * 250)
    pil = np.asarray(Image.fromarray(rgb).quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG))
    biz = floyd_steinberg(rgb, P.hedefler)
    oran = lambda i: np.bincount(i.ravel(), minlength=6) / i.size
    assert np.abs(oran(biz) - oran(pil)).max() < 0.01


def test_paketleme_soldaki_pikseli_ust_yariya_koyar():
    indeks = np.ones((480, 800), np.uint8)
    indeks[0, 0], indeks[0, 1], indeks[479, 799] = 5, 4, 3
    veri = paketle(indeks, P)
    assert len(veri) == 192_000
    assert (veri[0], veri[1], veri[-1]) == (0x65, 0x11, 0x13)


def test_paketleme_fugleramme_e6_ile_bayt_bayt_ayni():
    kaynak = Path.home() / "fugleramme/src"
    if not kaynak.exists():
        pytest.skip("~/fugleramme yok")
    sys.path.insert(0, str(kaynak))
    e6 = pytest.importorskip("fugleramme.e6")
    indeks = np.random.default_rng(1).integers(0, 6, (480, 800), np.uint8)
    sayfa = Image.fromarray(indeks)
    assert e6.encode(sayfa, 0, 0)[20:] == paketle(indeks, P)


def test_olcekleme_orani_korur_ve_kagitla_doldurur():
    s = olcekle(Image.new("RGB", (1440, 1080), (10, 20, 30)), P.boyut)
    assert s.size == (800, 480)
    assert s.getpixel((0, 240)) == KAGIT and s.getpixel((400, 0)) == (10, 20, 30)
    assert s.getpixel((79, 240)) == KAGIT and s.getpixel((80, 240)) != KAGIT


def test_dosya_arka_ucu(tmp_path):
    indeks = dither(Image.new("RGB", P.boyut, KAGIT), P)
    FileBackend(P, tmp_path / "alt/panel").goster(indeks)
    assert Image.open(tmp_path / "alt/panel.png").size == P.boyut
    assert (tmp_path / "alt/panel.bin").stat().st_size == 192_000


def test_yanlis_boyut_reddedilir():
    with pytest.raises(ValueError):
        dither(Image.new("RGB", (480, 800)), P)
