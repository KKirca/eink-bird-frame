"""audio/ altındaki indirmeleri BirdNET'in modeline uygun hale getirir:
48 kHz, mono, 16 bit WAV -> audio/wav/.

Kullanım:  uv run --with soundfile --with numpy scripts/donustur.py

Neden 48 kHz mono: BirdNET v2.4 3 saniyelik 48 kHz pencerelerle çalışır.
Önceden çevirince ses sunucusunun yeniden örneklemesine bel bağlamıyoruz.
Neden soundfile: sistemde ffmpeg yok, sistem libsndfile'ı (1.0.31) mp3 okuyamıyor;
PyPI'daki soundfile kendi mp3 destekli libsndfile'ını getiriyor.
"""

from pathlib import Path

import numpy as np
import soundfile as sf

HEDEF_SR = 48_000
kaynak = Path(__file__).resolve().parent.parent / "audio"
hedef = kaynak / "wav"
hedef.mkdir(exist_ok=True)

for dosya in sorted(p for p in kaynak.iterdir() if p.suffix in {".mp3", ".wav", ".flac"}):
    veri, sr = sf.read(dosya, dtype="float32", always_2d=True)
    mono = veri.mean(axis=1)
    if sr != HEDEF_SR:
        # Doğrusal ara değerleme: kuş sesi için yeterli; kalite kaybı modelin
        # 0-15 kHz bandını etkilemeyecek kadar küçük (kaynaklar zaten >=44.1 kHz).
        n = round(len(mono) * HEDEF_SR / sr)
        mono = np.interp(np.linspace(0, len(mono) - 1, n), np.arange(len(mono)), mono)
    # Tepe normalizasyonu: kayıtlar arası seviye farkı tespit eşiğini etkilemesin.
    tepe = np.abs(mono).max() or 1.0
    sf.write(hedef / f"{dosya.stem}.wav", (mono / tepe * 0.9).astype("float32"), HEDEF_SR, subtype="PCM_16")
    print(f"{dosya.name:32s} {sr:>6} Hz {veri.shape[1]}ch  {len(veri) / sr:6.1f} s")
