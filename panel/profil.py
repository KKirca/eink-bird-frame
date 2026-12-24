"""Panel profili: bir panel hakkında bilinen her şey, yalnızca veri olarak.

Bir mürekkebin üç ayrı yüzü var, karıştırılırsa renkler kayar:

- kod:     SPI'dan gönderilen 4 bit. Renk değil, "3 numaralı mürekkep" demek.
- hedef:   dithering'in hata hesabında kullandığı RGB.
- gorunen: camda gerçekten görünen, fotoğraftan ölçülmüş RGB. Yalnızca önizleme için.
"""

from dataclasses import dataclass

RGB = tuple[int, int, int]


@dataclass(frozen=True)
class Murekkep:
    ad: str
    kod: int
    hedef: RGB
    gorunen: RGB


@dataclass(frozen=True)
class PanelProfili:
    ad: str
    genislik: int
    yukseklik: int
    murekkepler: tuple[Murekkep, ...]
    # Yalnızca belirgin yeşil piksellerde kullanılan yeşil hedefi (fugleramme #487).
    yesil_hedef: RGB
    yenileme_sn: int

    @property
    def boyut(self) -> tuple[int, int]:
        return self.genislik, self.yukseklik

    @property
    def hedefler(self) -> tuple[RGB, ...]:
        return tuple(m.hedef for m in self.murekkepler)

    @property
    def yesil_hedefler(self) -> tuple[RGB, ...]:
        return tuple(self.yesil_hedef if m.ad == "yeşil" else m.hedef for m in self.murekkepler)

    @property
    def gorunenler(self) -> tuple[RGB, ...]:
        return tuple(m.gorunen for m in self.murekkepler)

    @property
    def kodlar(self) -> tuple[int, ...]:
        return tuple(m.kod for m in self.murekkepler)


# kod:     Waveshare epd7in3e.py ve Pimoroni inky_e673.py aynı kodları kullanıyor; 4 boş.
# hedef:   fugleramme PALETTE_6 (Pimoroni'nin iki paletinin %50 karışımı).
# gorunen: Waveshare 7.3" E6'da fotoğraftan kalibre edilmiş değerler, fatihak/InkyPi#824.
#          Tek panel ve telefon kamerası: yaklaşık değerler.
WAVESHARE_7IN3E = PanelProfili(
    ad='Waveshare 7.3" E6 (Spectra 6)',
    genislik=800,
    yukseklik=480,
    murekkepler=(
        Murekkep("siyah", 0, (0, 0, 0), (0, 0, 0)),
        Murekkep("beyaz", 1, (208, 209, 210), (179, 180, 180)),
        Murekkep("sarı", 2, (231, 222, 35), (210, 189, 56)),
        Murekkep("kırmızı", 3, (205, 36, 37), (149, 47, 44)),
        Murekkep("mavi", 5, (30, 29, 174), (54, 75, 141)),
        Murekkep("yeşil", 6, (29, 173, 35), (56, 92, 68)),
    ),
    yesil_hedef=(58, 91, 70),
    yenileme_sn=19,
)
