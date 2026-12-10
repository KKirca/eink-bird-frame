# Faz 0 — notlar

_Bu fazda ne yaptım, ne takıldı, ne öğrendim._

## Yapılanlar

- fugleramme `~/fugleramme`'ye sığ klonlandı (o zaman v0.28.1), `uv sync` geçti.
- 10 Aralık 2026: v1.0.0'a güncellendi. Sığ klon olduğu için `git pull` değil
  `git fetch --depth 1 origin main` + `git checkout --force --detach FETCH_HEAD`.
  `uv sync` sorunsuz.
- Sahte detector `uv run fugleramme-fake-detector --count 25 --seed 7` ile `:8090`'da,
  servis `uv run fugleramme-dev` ile `:8080`'de ayağa kalktı. Kiosk ve `/admin` açıldı.
- `--preview` ile PNG üretildi (komut `fugleramme-frame`, `fugleramme` diye bir giriş noktası yok):

  ```
  uv run fugleramme-frame --detector http://127.0.0.1:8090 --preview out/preview.png
  ```

  Çıktı 1440×1080 RGB, ~1.3 MB, 7 tür (seed 7 ile hep aynı yedi kuş).

## Veri akışı

```
detector (:8090, BirdNET-Go /api/v2)  --HTTP poll-->  fugleramme servisi  --render-->  PNG
                                                          |                            |
                                                          +-> kiosk (:8080)            +-> panel (Inky / harici)
```

Servis açılışta detector'a şunları soruyor: `/health`, `/settings/birdnet`, `/settings/locales`,
`/analytics/species/summary` (pencereye göre tarih aralığıyla), `/detections/recent?limit=10`.
Sonra **her 5 saniyede bir** `/detections/recent?limit=1` ile yeni tespit var mı diye bakıyor
(`settings.py: poll_seconds = 5`, admin'den 5 sn–15 dk arası seçilebiliyor). Yeni bir şey
gelince sayfayı baştan render ediyor.

Yani detector'ın fugleramme'ye karşı tek sözleşmesi BirdNET-Go'nun v2 REST API'si. Sahte
detector bu API'yi taklit ediyor; gerçeğine geçmek için portu değiştirmek yeterli.

## /admin'de neler var

- **Display:** mod (Collage / Latest bird / Newest arrival), geriye bakma penceresi
  (15 dk–tüm zamanlar), sayfadaki tür sayısı ve hangileri (en çok duyulan / en nadir /
  en son), yerleşim (Spiral / Voids), etiketler ve dil, yazı tipi, kenar boşlukları (paspartu için).
- **Frame → Outputs:** Inky Impression panel, **External e-ink panel** (v1.0.0 ile gelmiş),
  web görünümü. Döndürme, yenileme sıklığı (değişince / en fazla 5–60 dk'da bir).
- **Detector:** BirdNET-Go ya da BirdWeather istasyonu, adres, polling aralığı.
- **Security / System:** admin şifresi, güncellemeler, sistem bilgisi.

## Ölçümler

- `--preview` render süresi (süreç başlatma dahil, 3 tekrar): **~1.07 s**, tepe RSS **~105 MB**.
  i9-13900H'de. Pi'de birkaç kat yavaş olur ama e-ink yenilemesi zaten ~15-30 s, darboğaz değil.
- Servis içindeki ilk render 1600×1200'de (panel yokken varsayılan 13.3" boyutu) ~1.5 s.

## Faz 2 / 5 için önemli bulgu: harici panel çıkışı

v1.0.0, fugleramme'ye **harici e-ink panel** desteği eklemiş (`src/fugleramme/e6.py`).
Servis `/frame.e6` adresinden panelin doğrudan basabileceği hazır bir ikili dosya sunuyor:

- 20 baytlık başlık: `"E6F1"` sihirli sayısı, sürüm, kodlama, poll dakikası, genişlik,
  yükseklik, yük uzunluğu, CRC-32. Little-endian.
- Yük: piksel başına 4 bit (bir baytta iki piksel, soldaki üst nibble'da), panel
  denetleyicisinin kendi renk kodları, denetleyicinin okuduğu sırayla. 13.3" panel iki
  denetleyiciyle (CS0/CS1) yarım yarım sürülüyor.
- Desteklenen boyutlar: 4" 640×400, 5.7" 600×448, 7.3" 800×480, 7.5" 1024×600, 13.3" 1600×1200.

Fikir şu: panelin önüne bir mikrodenetleyici (ESP32 gibi) koyuluyor, o da bu dosyayı
HTTP'den çekip SPI'dan cama akıtıyor. Pi'nin panele bağlı olması gerekmiyor.

Bu, projenin "panel sürücüsünü kendim yazacağım" hedefini değiştirmiyor ama **ikinci bir
yol** açıyor: Faz 2'deki dithering + paketleme hattı, e6 formatıyla karşılaştırılabilir bir
referans buluyor. Faz 3'te "Pi + SPI" ile "Pi sadece sunucu + ESP32 + panel" arasında
seçim yapılabilir. Arduino deneyimi olduğu için ikincisi de doğal bir seçenek.

## Takıldığım yerler

- README'de `fugleramme --preview` yazıyor ama giriş noktasının adı `fugleramme-frame`.
- Detector başlamadan servis açılırsa "Detector unavailable" deyip bekliyor; sıralama önemli.
- Panel kütüphanesi yokken servis `Inky library unavailable ... running web-only` uyarısı
  verip sadece web modunda çalışıyor. Beklenen davranış.

## Kararlar ve nedenleri

- Sahte detector `--seed 7` ile çalıştırılıyor: her seferinde aynı tespitler geliyor, bir
  değişikliğin etkisi rastgelelikten ayrılabiliyor.
