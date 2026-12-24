# Faz 3 — notlar

_Bu fazda ne yaptım, ne takıldı, ne öğrendim._

## Yapılanlar

İlk araştırma turu (10 Aralık 2026). Karar ve sipariş henüz verilmedi.

### Pi modeli: Faz 1 ölçümünden çıkan sınırlar

- BirdNET-Go RSS **~440 MB**, fugleramme render **~105 MB** tepe, üstüne OS.
  → **Pi Zero 2 W (512 MB) elenir.** 2 GB sınırda yeter, **4 GB rahat.**
- Inference i9'da 34 ms / pencere, gerçek zamanlı bütçe 1500 ms / pencere (~44× pay).
  Pi 4 ve Pi 5'in ikisi de muhtemelen yetişir; kesin sayı için Pi'de `birdnet-go benchmark`.
- **BirdNET Pi'de mi, ayrı makinede mi?** Ölçüme göre Pi'de çalışabilir; ayrı makine
  gerekmiyor. Tek kutu = daha basit kurulum, fugleramme'nin compose'u da bu düzende.

Pi 5 4 GB Türkiye fiyatları (tarih ve stok satıcıya göre değişiyor, kesin değil):

| Satıcı | Fiyat (KDV dahil) | Stok |
|---|---:|---|
| Deneystore | ~4.429 TL | ? |
| Robolink | ~6.120 TL (havale) | ? |
| Robotistan | ~6.983 TL | yok |
| Direnc.net | ~8.020 TL | yok |
| Amazon.com.tr (Robotistan) | ~8.391 TL | var |

Pi 4 fiyatlarına bakılmadı; Pi 5'ten ucuzsa ve 4 GB ise o da aday.

### Panel

fugleramme'nin harici panel listesi ve Inky boyutları: 4" 640×400, 5.7" 600×448,
**7.3" 800×480**, 7.5" 1024×600, 13.3" 1600×1200. 7.3" Spectra 6 (6 renk) en mantıklı
orta nokta: fugleramme'nin harici panel formatı (`e6.py`) bu camı doğrudan destekliyor,
Faz 2'deki palet de 6 renk.

| Seçenek | Fiyat | Not |
|---|---:|---|
| Waveshare 7.3" E6 (SAMM Market) | 6.777 TL KDV dahil | **stokta yok** |
| Waveshare 7.3" E6 (resmi mağaza) | $57.99–77.99 | sürücü HAT'lı/HAT'sız; kargo + gümrük ayrı |
| Waveshare 7.3" E6 (AliExpress) | ~$72–87 | HAT dahil olup olmamasına göre |
| Pimoroni Inky Impression 7.3" (2025) | £66.25 (Pimoroni UK), ~€79 (EU, stokta yok) | hazır kütüphane, kendi sürücüsünü yazma hedefiyle çelişir |

Pimoroni'nin notu: Nisan 2026'dan sonraki 7.3" Inky'ler yeni "AC waveform" Spectra 6 cam
kullanıyor. Yenileme biraz uzun, renk ve gölgelenme daha iyi. Waveshare modüllerinde aynı
geçişin olup olmadığına bakılmadı.

**Waveshare'in Pimoroni'ye karşı artısı:** ucuz. Resmi `e-Paper` deposunda Python örnek
sürücüsü var (`epd7in3e.py`); yine de SPI komut dizisi datasheet'ten okunup elle yazılacak,
ki projenin asıl hedefi bu. Örnek sürücü Faz 4'te camı doğrulamak için kullanılır.

### Faz 0'dan gelen ikinci mimari seçenek

fugleramme v1.0.0 `/frame.e6` adresinden panelin doğrudan basabileceği 4bpp bir ikili dosya
sunuyor (ayrıntı `notes/faz-0.md`). Yani:

- **A)** Pi + panel SPI ile Pi'ye bağlı. Sürücü Python'da, Pi'de. (Asıl plan.)
- **B)** Pi sunucu olarak bir yerde, panel + ESP32 çerçevede. ESP32 `/frame.e6`'yı WiFi'dan
  çeker ve SPI'dan basar. Sürücü C/C++'ta, mikrodenetleyicide. Çerçevede sadece pil/USB +
  ESP32 olur, Pi mikrofonla birlikte pencere kenarında durabilir.

B gömülü sistemler açısından daha öğretici, ama ESP32 ve WiFi işi Faz 0–3 zaman bütçesine
sığmayabilir. Karar Kuzey'in.

## Alışveriş araştırması, 2. tur (24 Aralık 2026) — öneri, henüz sipariş yok

Ölçüt: düşük-orta bütçe. Aşağıdaki stoklar satıcı sayfasından ya da Akakçe'den okundu; değişebilir.

| Parça | Fiyat (KDV dahil) | Durum |
|---|---:|---|
| Waveshare 7.3" E6, SAMM (kod 27875) | 7.106 TL | **stokta, 9 adet** (10 Aralık'ta yoktu) |
| Pi 5 4 GB, Robotistan | 8.001 TL | stokta |
| Pi 4 4 GB, Akakçe en ucuz | 7.100 TL | stokta; Pi 5'e göre fark küçük |
| Pi 5 2 GB | 5.267–7.904 TL | bakılan 6 satıcıda ve Amazon'da yok |
| Pi Zero 2 W | 1.091–1.708 TL | makul fiyatlı satıcıların hepsinde yok |

**Tuzak:** Akakçe'de "Zero 2 W Header, 1.099,90 TL" görünen ilanın ürün adı "Zero **W** Header",
yani eski tek çekirdekli model. Alınmayacak.

### İki yol

| | Ekonomik | Tek kutu |
|---|---:|---:|
| Panel | 7.106 | 7.106 |
| Kart | Zero 2 W (header'lı) ~1.700 | Pi 5 4 GB 8.001 |
| Güç adaptörü | ~470 | 510 |
| Soğutucu | — | 345 |
| microSD 64 GB | 883 | 883 |
| Mikrofon: BOYA BY-M1 + USB ses kartı | başta gerekmez | 717 + 92 |
| **Toplam** | **~10.200 TL** | **~17.700 TL** |

**Öneri: ekonomik yol.** BirdNET-Go dizüstünde kalır (zaten kurulu), Zero 2 W yalnızca
fugleramme'yi ve paneli sürer. Mimari A değişmiyor: panel yine SPI ile Pi'ye bağlı, sürücü Python'da.
fugleramme Zero 2 W'yi "yalnızca çerçeve" için resmen destekliyor (15 kuş ~12 s).
Faz 1'deki "Zero 2 W elenir" sonucu BirdNET aynı kartta çalışırsa geçerli.
Bedeli: dizüstü kapalıyken yeni kuş gelmez; panel son sayfayı elektriksiz de korur.

- **Mikrofon:** önce dizüstünün kendi mikrofonu. Yetmezse BY-M1 (3,5 mm) + USB ses kartı.
  Clippy EM272 topluluğun önerdiği seçenek ama yurt dışından geliyor, şimdilik gerek yok.
- **Yurt dışından panel avantajlı değil:** 30 € kolaylığı 2026 başında kalktı. Haberlere göre AB dışı
  %60 vergi + KDV; HAT'lı panel 77,99 $ → kargo hariç ~150 $, SAMM 138 $ (+KDV).
- **SAMM'a sorulacak:** Driver HAT kutuya dahil mi? 27875 Waveshare'in HAT (E) sayfasının kodu, ama
  SAMM ilanı içeriği açıkça yazmıyor.

### Durum: bütçe onayı bekleniyor (24 Aralık 2026)

- Satın alma talebi hazırlandı. Önerilen: tek kutu, 17.672 TL (üst sınır 19.500 TL).
  Yedek: ekonomik yol, ~10.200 TL (üst sınır 11.200 TL). Yukarıdaki "öneri: ekonomik yol"
  ilk değerlendirmeydi; Zero 2 W bulunamadığı ve dizüstü sabah kapalı olabileceği için değişti.
- Panel fiyatı aynı gün 7.106 → 7.124 TL oldu (dolara bağlı).
- Siparişten önce SAMM'a sorulacak: Driver HAT ve kablolar kutuda mı?
- Kart seçimi kesinleşmedi. Çerçevenin ahşap/cam kısmı tutarlara dahil değil.
- Parçalar gelince: Faz 4 (Pi kurulumu, üretici örneğiyle ilk görüntü), sonra gri rampa testi.

## Takıldığım yerler

- Robotistan ve Robot Sepeti'nde 7.3" E6 ilanı bulamadım; elle bakılmalı.
- Fiyatların hepsi arama sonuçlarından, ilan tarihleri belirsiz. Sipariş öncesi her satıcı
  sayfası elle kontrol edilmeli.

## Ölçümler

Faz 1'den: BirdNET 34 ms/pencere (i9), RSS 438 MB. Bkz. `notes/faz-1.md`.

## Kararlar ve nedenleri

### Mimari: **A** (15 Aralık 2026)

Panel SPI ile doğrudan Pi'ye bağlanacak, sürücü Python'da, Pi'de. B (ESP32 + WiFi) elendi.

Gerekçeler:

1. **B, projenin öğrenme hedefini ortadan kaldırıyor.** `src/fugleramme/e6.py` okundu:
   `/frame.e6` yükü "kontrolcülerin kendi renk kodları", bayt başına iki piksel, camın
   okuduğu sırada. Yani dithering ve cam sırasına paketleme fugleramme tarafında zaten
   yapılmış. B'de ESP32'nin işi byte akıtmak; Faz 2'nin tamamı (renk kuantalama,
   Floyd–Steinberg, palet eşleme) devre dışı kalıyor.
2. **B kesinlikle daha pahalı:** A'nın donanımı + ESP32 + beslemesi (~200–400 TL).
   Elde ESP32 yok.
3. **Zaman.** B, WiFi yığını, HTTP, CRC ve kısıtlı RAM'de bellek yönetimi ekliyor; üstüne
   ikinci bir araç zinciri ve ekransız/kabuksuz hata ayıklama. 800×480 4bpp = 187 KB,
   ESP32'ye sığar ama WiFi yığınıyla birlikte parça parça akıtmak gerekir. Yapılabilir,
   3 haftalık bütçeye sığmaz.
4. A'da istenen gömülü deneyim zaten var: SPI komut dizisi datasheet'ten elle yazılacak.
   (Düzeltme, 24 Aralık 2026: burada "Waveshare'in hazır kütüphanesi yok" yazıyordu, yanlış;
   resmi `epd7in3e.py` var. Elle yazmak zorunluluk değil, tercih. Kararı 1–3 taşıyor.)

**B kapanmadı.** `/frame.e6` yerinde duruyor ve Pi tarafında hiçbir şey değişmeden
ESP32'li istemci ikinci sürüm olarak eklenebilir.

### Hâlâ açık

- Kart: ekonomik yol (Zero 2 W, stok bekleniyor) mu, tek kutu (Pi 5 4 GB) mu
- Panel: SAMM öneriliyor, HAT içeriği sorulacak

## Kaynaklar

- [SAMM Market — 7.3" E6](https://market.samm.com/en/73-inc-e-ink-spectra-6-e6-tam-renkli-e-paper-ekran-800480)
- [Waveshare — 7.3inch e-Paper HAT (E)](https://www.waveshare.com/7.3inch-e-paper-hat-e.htm)
- [Pimoroni — Inky Impression](https://shop.pimoroni.com/en-us/products/inky-impression)
- [Pimoroni wholesale — AC waveform notu](https://wholesale.pimoroni.com/products/inky-impression-7-3)
- [Deneystore — Pi 5 4GB](https://www.deneystore.com/raspberry-pi-5-4gb-pmu2843)
- [Robolink — Pi 5 4GB](https://www.robolinkmarket.com/raspberry-pi-5-4gb)
- [Robotistan — Pi 5 4GB](https://www.robotistan.com/raspberry-pi-5-4gb)
- [Direnc.net — Pi 5 4GB](https://www.direnc.net/raspberry-pi-5-4gb)
- [Amazon.com.tr — Pi 5 4GB](https://www.amazon.com.tr/Raspberry-Pi-4GB-Quad-Core-ARMA76/dp/B0CK3L9WD3)
