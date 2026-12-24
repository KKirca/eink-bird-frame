# Faz 2 — notlar

_24 Aralık 2026. Plan "kodu Kuzey yazacak"tı; Kuzey'in isteğiyle araştırmayı ve kodu Claude yaptı._

## Yapılanlar

`panel/` paketi, dosya arka ucuyla çalışıyor:

```
BirdNET-Go -> scripts/sayfa-uret.py (fugleramme'nin 800x480 panel sayfası, dither'sız)
  -> olcekle -> koyulastir -> Floyd–Steinberg -> FileBackend: .png (görünüm) + .bin (SPI verisi)
```

```
bash scripts/birdnet-baslat.sh
uv run --project ~/fugleramme python scripts/sayfa-uret.py out/sayfa.png 0
uv run python -m panel out/sayfa.png out/panel
uv run pytest
```

Faz 1'in gerçek tespitleriyle sonuç (üst: sayfa, alt: sanal panel; %100 boyutta bakılmalı):

![karşılaştırma](../docs/faz2-karsilastirma.png)

_Kuş görselleri: fugleramme, CC BY-SA 4.0. Bu görsel de aynı lisansla._

## İki sorunun cevabı

**1. Hangi özellik kimi ilgilendiriyor?** Boyut ve hedef renkler üst katmanı (ölçekleme,
dithering); denetleyici kodları, bayt sırası ve yenileme süresi yalnızca arka ucu.

**2. Hata hangi renge göre hesaplanmalı?** İlke: camda *görünen* renge göre. Hata "istediğim
eksi elde ettiğim"dir; elde edilen yanlış bilinirse yanlış miktar komşulara yayılır.
Ama gerçek panelde bu ilke tek başına yetmemiş:

- Yeşil mürekkep çok koyu, (58, 91, 70). Hedef olarak parlak yeşil (29, 173, 35) verilince
  yeşil florya **kahverengi** çıkıyor.
- Her yerde koyu yeşil verilince griler yeşile kayıyor, çünkü koyu yeşil koyu griye yakın.
- fugleramme'nin çözümü (#487, #496): sayfayı iki kez dither et, koyu yeşili yalnızca
  görselin kendisi belirgin yeşilse kullan. Biz de bunu yapıyoruz.

## Gerçek panelle karşılaştırma

Kaynak: [#496](https://github.com/arnegiacomo/fugleramme/pull/496)'daki Inky 13.3" fotoğrafı.
Aynı levhalar (600x800) bizim kodla üretildi. Gövdeden bir bölgenin tonu, kâğıda göre:

| Kuş | Palet | Fotoğraf | Bizim simülasyon |
|---|---|---:|---:|
| Yeşil florya | stok | 4° (kahverengi) | 18° (kahverengi) |
| Yeşil florya | yeşil düzeltmeli | 52° (yeşil) | 78° (yeşil) |
| Leş kargası | ikisi de | 277–279° | 297° |

Yön ve etki aynı, mutlak ton 14–26° kayık. Fotoğraf sıcak ışıkta, beyaz dengesi yaklaşık ve
bölge elle seçildi; bundan ince ayar çıkarılamaz.

Florya için mürekkep pikselleri:

| | Siyah | Mavi | Yeşil |
|---|---:|---:|---:|
| #496, düzeltmeli | 16.960 | 2.137 | 31.193 |
| Biz, #496 metnindeki doygunluk eşiği (%22) | 18.708 | 2.142 | 31.301 |
| Biz, birleşen koddaki eşik (%38), kullandığımız | 19.306 | 3.774 | 27.608 |

Siyah farkının ~1.900'ü levhadaki kuş adı yazısı.

## Ölçümler

- Ön işleme fugleramme `main` ile piksel piksel aynı (iki levhada 0 fark).
- Paketleme `e6.py` ile bayt bayt aynı; 800x480 = 192.000 bayt.
- Floyd–Steinberg, sıralı ders kitabı döngüsüyle birebir aynı sonuç; 600x800'de ~0,19 s (i9).
- `python -m panel` uçtan uca 0,63 s. Pi'de birkaç kat yavaş olur; yenileme zaten ~19 s.

## Kararlar ve nedenleri

- **Kırpma değil, kenar boşluğu.** Kırpma kuş kuyruğu ya da adı kesebilir. Pratikte ikisi de
  gerekmiyor: fugleramme sayfayı doğrudan 800x480 diziyor.
- **Girdi `/frame.png` değil:** o zaten dither'lı.
- **Ön işleme fugleramme'den uyarlandı** (MIT, atıf dosyada). Sabitleri gerçek panelde ayarlanmış.
- **Çapraz işlem:** x + 2y'si aynı olan pikseller birbirini beklemez, numpy ile birlikte işlenir.

## Panel gelmeden bilinemeyecekler

- Bizim camın gerçek renkleri. `gorunen` değerleri başka birinin Waveshare 7.3" E6'sından,
  telefon fotoğrafıyla ([InkyPi #824](https://github.com/fatihak/InkyPi/issues/824)).
- Aynı kaynak, Pimoroni renklerinin o panelde grileri maviye kaydırdığını söylüyor. Bizim
  hedef palet Pimoroni tabanlı; Faz 5'te gri rampa basıp bakılmalı, düzeltme yalnızca `profil.py`'de.
- Yeşil düzeltmesi 13.3" Inky'de sınanmış, 7.3" Waveshare'de değil.

## Kaynaklar

- fugleramme [#487](https://github.com/arnegiacomo/fugleramme/issues/487), [#496](https://github.com/arnegiacomo/fugleramme/pull/496)
- [InkyPi #824](https://github.com/fatihak/InkyPi/issues/824) — Waveshare 7.3" E6 ölçümleri
- [esp32-photoframe, MEASURED_PALETTE](https://github.com/aitjcize/esp32-photoframe/blob/main/docs/MEASURED_PALETTE.md)
- [Pimoroni inky_e673.py](https://github.com/pimoroni/inky/blob/main/inky/inky_e673.py), [Waveshare epd7in3e.py](https://github.com/waveshareteam/e-Paper/blob/master/RaspberryPi_JetsonNano/python/lib/waveshare_epd/epd7in3e.py)
