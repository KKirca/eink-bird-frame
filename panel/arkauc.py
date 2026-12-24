"""Arka uçlar. Üst katman yalnızca `goster(indeks)` çağırır; indekslerin dosyaya mı cama mı
gittiğini bilmez. Faz 5'teki SpiBackend de aynı arayüzü uygulayacak."""

from pathlib import Path
from typing import Protocol

import numpy as np
from PIL import Image

from .profil import PanelProfili


def paketle(indeks: np.ndarray, profil: PanelProfili) -> bytes:
    """Denetleyicinin beklediği akış: piksel başına 4 bit, soldaki piksel üst yarıda."""
    if indeks.shape != (profil.yukseklik, profil.genislik):
        raise ValueError(f"indeks {indeks.shape}, panel {profil.boyut}")
    kod = np.array(profil.kodlar, np.uint8)[indeks]
    return ((kod[:, 0::2] << 4) | kod[:, 1::2]).tobytes()


def boya(indeks: np.ndarray, renkler) -> Image.Image:
    return Image.fromarray(np.array(renkler, np.uint8)[indeks])


class ArkaUc(Protocol):
    def goster(self, indeks: np.ndarray) -> None: ...


class FileBackend:
    """Sanal panel: camda görünecek renklerle PNG ve SPI'ya gidecek ham baytlar."""

    def __init__(self, profil: PanelProfili, taban: Path):
        self.profil = profil
        self.png = taban.with_suffix(".png")
        self.bin = taban.with_suffix(".bin")

    def goster(self, indeks: np.ndarray) -> None:
        veri = paketle(indeks, self.profil)
        self.png.parent.mkdir(parents=True, exist_ok=True)
        boya(indeks, self.profil.gorunenler).save(self.png)
        self.bin.write_bytes(veri)
