"""fugleramme'nin panel sayfasını dither'dan ÖNCEKİ haliyle, panel boyutunda PNG olarak yazar.

Kullanım:  uv run --project ~/fugleramme python scripts/sayfa-uret.py out/sayfa.png [saat]

saat: geriye bakma penceresi, 0 = tüm zamanlar; verilmezse fugleramme ayarı geçerli.

Neden /frame.png ya da /collage.png değil: ilki zaten dither'lı, ikincisi web için kâğıt
dokulu ve başka boyutta. Burada servis döngüsünün panel için kurduğu bağlam kuruluyor
(düz kâğıt, 800x480), yalnızca son dither adımı atlanıyor.
"""

import sys
from dataclasses import replace
from pathlib import Path

from fugleramme import modes
from fugleramme.cli import parse_args
from fugleramme.config import PANEL_SIZES, Config
from fugleramme.languages import namer
from fugleramme.service import detector

cikti = Path(sys.argv[1])
a = parse_args(["--detector", "http://127.0.0.1:8090"])
config = Config(images_dir=a.images, detector_url=a.detector, output_path=a.output,
                host=a.host, port=a.port, config_path=a.config)
depo, kaynak = detector(config)
ayar = depo.get()
if len(sys.argv) > 2:
    ayar = replace(ayar, lookback_hours=float(sys.argv[2]))
adlar = namer(ayar.primary_language, ayar.secondary_language, config.config_path.parent)
try:
    ctx = modes.context(kaynak, config.images_dir, ayar, adlar,
                        ayar.oriented(PANEL_SIZES["7.3"]), textured=False, panel=True)
    sayfa = modes.render(ctx)
finally:
    kaynak.close()
cikti.parent.mkdir(parents=True, exist_ok=True)
sayfa.convert("RGB").save(cikti)
print(f"{cikti} {sayfa.size[0]}x{sayfa.size[1]}")
