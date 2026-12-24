"""Kullanım:  uv run python -m panel sayfa.png out/panel"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from .arkauc import FileBackend
from .dither import dither
from .hazirla import olcekle
from .profil import WAVESHARE_7IN3E as PROFIL

p = argparse.ArgumentParser(prog="panel", description="Sayfayı sanal panele basar.")
p.add_argument("sayfa", type=Path, help="tam renkli sayfa (dither'lı /frame.png değil)")
p.add_argument("cikti", type=Path, help="uzantısız çıktı yolu; .png ve .bin yazılır")
a = p.parse_args()

indeks = dither(olcekle(Image.open(a.sayfa), PROFIL.boyut), PROFIL)
arka_uc = FileBackend(PROFIL, a.cikti)
arka_uc.goster(indeks)
for m, n in zip(PROFIL.murekkepler, np.bincount(indeks.ravel(), minlength=6), strict=True):
    print(f"{m.ad:8s} %{100 * n / indeks.size:5.1f}")
print(f"{arka_uc.png}\n{arka_uc.bin} ({arka_uc.bin.stat().st_size} bayt)")
