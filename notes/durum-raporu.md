# Durum raporu — 24 Aralık 2026

> Sonradan: Faz 2 aynı gün tamamlandı, bkz. `faz-2.md`.

Faz 0 ve 1 bitti, Faz 2 başlanmadı, Faz 3 yarım. Faz 2'yi bekleten bir satın alma kararı yok.

## Fazların gerçek durumu

| Faz | Durum | Dayanak |
|---|:---:|---|
| 0 | ☑ | Notlar ve `out/preview-faz0.png` var. |
| 1 | ☑ | `out/olcum.csv`'den yeniden hesaplandı: ortalama %41, p50/p90/p99 21/36/712, tepe 438 MB; notla aynı. |
| 2 | ☐ | `faz-2.md` boş şablon. |
| 3 | ◐ | Mimari A ve 4 GB RAM kararı var. Pi modeli, panel tedariki, mikrofon ve bütçe açık. |
| 4–6 | ☐ | Başlanmadı. |

README'de Faz 3'ün iki tiki geri açıldı:

- **Pi modeli:** 4 GB ve "BirdNET Pi'de çalışacak" belli, Pi 4 mü 5 mi açık.
- **Pimoroni ile karşılaştırma:** fiyat var, kargo süresi ve gümrük yok.

## Yerel ile GitHub arasındaki fark (rapor anında)

- Push edilmemiş 3 commit: `0ab2933` (Faz 0), `23b5654` (Faz 1), `96edc10` (Faz 3).
- Commit edilmemiş: `notes/faz-3.md` (mimari A kararı).
- GitHub yerelden ileride değildi. Bu raporla birlikte hepsi push edildi.

## Araya giren değişiklikler

**fugleramme:** yerelde `4a7779d` (v1.0.0 + 29 commit). Upstream v1.1.0 (15 Aralık) ve
v1.2.0 (20 Aralık) çıkardı; `main` 81 commit ileride.

| Değişiklik | Bizim için anlamı |
|---|---|
| #487, yeşil mürekkep (v1.2.0 sonrası, yalnızca `main`'de) | Gerçek yeşil, paletteki yeşilden çok daha koyu; yeşil tüyler kahverengi/gri çıkıyormuş. Palet seçimi için doğrudan ders. |
| Beyaz tüylerdeki soluk çizgilerin koyulaştırılması (v1.1.0) | `dither.py` 93 satırdan 174'e çıktı. |
| `e6.py` | Değişmedi, referans olarak geçerli. |
| Donanım belgesi | BirdNET'li kurulum için Pi 5 2 GB öneriyor; bizim karar 4 GB. |

Öneri: Faz 2 boyunca güncellememek (daha kısa `dither.py`, sabit referans), Faz 4'ten önce güncellemek.

**BirdNET-Go:** `~/birdnet-go` duruyor, `20261122` hâlâ en yeni sürüm, arşivin checksum'ı
tutuyor. Rapor anında çalışmıyordu; başlatılıp denenmedi.

## Açık kararlar

1. Pi 4 mü Pi 5 mi, hangi satıcı (4 GB, 2 GB önerisine karşı bir daha tartılabilir)
2. Panelin kesin modeli ve tedarik yolu
3. Mikrofon
4. Toplam bütçe
5. Ölçeklemede kırpma mı, kenar boşluğu mu (Faz 2 içinde)

## Çürüme ve tutarsızlıklar

Düzeltildi:

- `faz-3.md`: "Waveshare'in hazır Python kütüphanesi yok" yanlıştı. Resmi `e-Paper`
  deposunda `epd7in3e.py` var (başlatma dizisi, paketleme, kuantalama). Sürücüyü elle
  yazmak zorunluluk değil, tercih. A kararını 1–3. gerekçeler taşıyor.
- README: `dither.py` "50 satır" değil 93; Faz 1 girişi kaldırılmış dosya analizini varsayıyordu.
- `scripts/cal-ve-olc.sh`: BirdNET çalışmıyorken sessizce çıkıyordu, artık hata mesajı veriyor.

Duruyor:

- `faz-0.md`, `e6` için beş boyut sayıyor; `/frame.e6` yalnızca 7.3", 7.5" ve 13.3" destekliyor.
- `faz-1.md` tablosunda "boşta (önce)" evresi yok: ortalama %121, 19 örnekteki iki ~%1000
  tepe yüzünden. Boşta yükü %20 diye okunmamalı.
- `scripts/donustur.py` alçak geçiren filtre kullanmıyor. Eldeki kayıtlarda sorun yok;
  96 kHz kayıt gelirse örtüşme (aliasing) olur.

## Faz 2 adımları

Çalışma varsayımı: 7.3" Spectra 6, 800×480, 6 renk.

| # | Adım | Bitti sayılması için |
|:---:|---|---|
| 1 | Panel profili: çözünürlük, renkler (panele gönderilen ve camda görünen ayrı), denetleyici kodları, yenileme süresi | İkinci panel yalnızca veri ekleyerek tanımlanabiliyor |
| 2 | Test girdileri: gri rampa, renk rampası, düz renkler, `preview-faz1-gercek.png` | Sabit bir test seti var |
| 3 | Ölçekleme: 4:3 → 5:3, kırpma/boşluk kararı | Oran bozulmuyor, gerekçe `faz-2.md`'de |
| 4 | Dithering'siz kuantalama: en yakın palet rengi | Bantlaşma görülüyor ve açıklanabiliyor |
| 5 | Floyd–Steinberg, gri, 1 bit | Rampanın yerel ortalaması korunuyor |
| 6 | Floyd–Steinberg, 6 renk; hata üç bileşenli vektör | Pillow çıktısıyla makul ölçüde benzeşiyor |
| 7 | Palet deneyi: "gönderilen" ve "görünen" renklerle aynı görüntü | Fark açıklanabiliyor (sonra #487 okunur) |
| 8 | Arka uç arayüzü ve `FileBackend` | Üst katman çıktının nereye gittiğini bilmiyor |
| 9 | 4 bit paketleme | Aynı indeks görüntüsünde `e6.py` yüküyle bayt bayt aynı |
| 10 | Karşılaştırma ve ölçüm | Kayıplar ve süre `faz-2.md`'de |

- Ölçekleme dithering'den önce gelmeli; sonra yapılırsa nokta deseni bozulur.
- `/frame.png` girdi olamaz, zaten dither'lı. Belgeye göre `/collage.png` panel oranında tam
  renk verebiliyor (denenmedi).
- `dither.py` Floyd–Steinberg'i kendisi yazmıyor, Pillow'a yaptırıyor.

## Hangi karar neyi bloke ediyor

| Karar | Bloke ettiği |
|---|---|
| Kırpma / kenar boşluğu | Adım 3'ün bitişi; 4–7 test desenleriyle yürür |
| Panelin kesin modeli | Adım 1'in son değerleri; 7.3" E6 varsayımıyla hepsi ilerler |
| Pi modeli, mikrofon, bütçe | Faz 2'de hiçbir şeyi; Faz 3 siparişini ve Faz 4'ü |
