# Faz 1 — notlar

_Bu fazda ne yaptım, ne takıldı, ne öğrendim._

## Yapılanlar

Zincir uçtan uca çalışıyor, mikrofon olmadan:

```
xeno-canto kaydı → scripts/donustur.py (48 kHz mono WAV)
  → paplay → PulseAudio null sink "birdnet_kablo"
  → .monitor kaynağı → BirdNET-Go (:8090, gerçek zamanlı mod)
  → SQLite + /api/v2 → fugleramme (:8080) → sayfa
```

1. **BirdNET-Go Docker'sız kuruldu.** Makinede Docker yok, kurmak için sudo gerekiyor.
   BirdNET-Go GitHub sürümlerinde hazır `linux-amd64` tarball yayınlıyor; fugleramme'nin
   compose dosyasının sabitlediği sürümle aynısı (`20261122`) indirildi, `checksums.txt`
   ile doğrulandı, `~/birdnet-go/app/`'e açıldı. `.so`'lar `LD_LIBRARY_PATH` ile bulunuyor.
2. **Config** `~/birdnet-go/run/config.yaml`: web portu `8090` (fugleramme varsayılan olarak
   oraya bakıyor, yani fugleramme tarafında hiçbir şey değişmedi), ses aygıtı `pulse`,
   konum Türkiye'nin kabaca merkezi (39.0, 35.0). Konum, aralık filtresinin bölgede olmayan
   türleri elemesi için.
3. **Kayıtlar:** `scripts/xc-indir.sh` ile 5 tür × 2 kayıt, `scripts/donustur.py` ile WAV'a.
4. **Başlatma:** `scripts/birdnet-baslat.sh`. **Ölçüm:** `scripts/cal-ve-olc.sh`.
5. `fugleramme-check --detector http://127.0.0.1:8090` → **all good** (8 tür, son tespit,
   ömür listesi, isim dilleri hepsi ok).
6. Gerçek tespitlerle sayfa: `out/preview-faz1-gercek.png`.

## Tespitler (eşik 0.7, hassasiyet 1.0, overlap 1.5)

| Tür | İngilizce | Tespit | Min güven | Max güven | Not |
|---|---|---:|---:|---:|---|
| *Passer domesticus* | House Sparrow | 8 | 0.73 | 0.87 | hedef ✓ |
| *Turdus merula* | Eurasian Blackbird | 8 | 0.91 | 1.00 | hedef ✓ |
| *Parus major* | Great Tit | 5 | 1.00 | 1.00 | hedef ✓ (ikinci denemede, aşağıya bak) |
| *Pica pica* | Eurasian Magpie | 3 | 0.86 | 0.98 | hedef ✓ |
| *Streptopelia decaocto* | Eurasian Collared-Dove | 3 | 0.84 | 0.96 | hedef ✓ |
| *Passer hispaniolensis* | Spanish Sparrow | 6 | 0.70 | 0.92 | misafir |
| *Upupa epops* | Common Hoopoe | 2 | 0.94 | 0.97 | misafir |
| *Luscinia megarhynchos* | Common Nightingale | 1 | 0.83 | 0.83 | misafir |

Not: baştankara satırı ilk koşudaki (0 tespit) ve ikinci koşudaki ötüş kayıtlarının toplamı;
diğer türler iki koşu boyunca iki kez çalındı.

**Misafirler doğrulanmadı.** xeno-canto sayfasındaki "Background species" alanını
otomatik ayıklayamadım. İbibik baştankara kaydından (XC877996) sonra geldi; Türkiye'de
yaygın ve 0.94+ güven, büyük ihtimalle kaydın arka planında gerçekten var.
*Passer hispaniolensis* (İspanyol serçesi) ilginç: Türkiye'de ev serçesiyle aynı yerlerde
yaşıyor ve sesleri çok benzer. Serçe kayıtlarında 0.70–0.92 arası çıkıyor. Bu ya gerçek
bir karışık sürü ya da model iki serçeyi ayıramıyor. Yanlış pozitif mi değil mi bilmek
için kayıtları dinleyip spektrogramlara bakmak lazım (BirdNET web arayüzünde var:
http://127.0.0.1:8090).

## Takıldığım yerler

- **BirdNET-Go'da çevrimdışı dosya analizi CLI'dan kaldırılmış.** `20261122` sürümünde
  `file`/`directory` komutu yok; sadece `serve`, `benchmark`, `range` vb. var. README'deki
  "wiki'den dosya analizi komutunu bul" maddesi bu yüzden geçersiz. Çözüm: sanal kablo.
  Aslında daha iyi oldu, çünkü Pi'deki gerçek zamanlı yolun birebir aynısını test ediyor.
- **xeno-canto API v2 kapandı, v3 hesap anahtarı istiyor.** Web arama sayfası
  (`/explore?query=...`) anahtarsız açık; ID'ler oradan, dosya `/ID/download`'dan.
  Anahtar alınırsa betik API'ye geçirilebilir, daha temiz olur.
- **ffmpeg yok, sistem libsndfile'ı (1.0.31) mp3 okumuyor.** PyPI `soundfile` kendi mp3
  destekli libsndfile'ını getiriyor: `uv run --no-project --with soundfile --with numpy`.
- **xeno-canto orijinal dosyayı veriyor:** "mp3" diye inen dosyaların bir kısmı WAV
  (24/32 bit). İndirici artık uzantıyı `file` çıktısına göre koyuyor.
- **İlk baştankara kayıtları kötüydü:** iki ayrı XC ID'si aynı dosyaydı (md5 aynı) ve
  içerik yavru dilenme sesiydi, ötüş değil. BirdNET hiç tespit etmedi. `type:song` ile
  yeniden indirilen kayıtlarda 5 tespit, hepsi 1.00. Çıkarım: **çerçeve yuvadaki yavruları
  büyük ihtimalle tanımayacak**, test verisi seçerken ses tipine dikkat.
- `pkill -f desen` kendi kabuğunu öldürüyor, çünkü komut satırında desen geçiyor. `[d]esen` hilesi.
- İlk ölçüm betiği `top` kullanıyordu: Türkçe locale'de ondalık virgül awk'ı bozdu
  (`0,4g` → 0). `/proc/PID/stat` ve `/proc/PID/status`'a geçildi.

## Ölçümler

Makine: i9-13900H (20 iş parçacığı), 31 GB RAM. BirdNET v2.4 FP32, 20 thread.

**Model benchmark (`birdnet-go benchmark`):** 3 saniyelik pencere başına inference

| Yöntem | Süre | Verim |
|---|---:|---:|
| Standart CPU | **34 ms** | 28.7 inf/s |
| XNNPACK | 52 ms | 19.0 inf/s |

XNNPACK bu x86 makinede daha yavaş çıktı (config'de `usexnnpack: true`). ARM'da durum
farklı olabilir, Pi'de ikisi de ölçülmeli.

**Gerçek zamanlı çalışma (`scripts/cal-ve-olc.sh`, saniyede bir örnek, ham veri `out/olcum.csv`):**

| Evre | Örnek | CPU ort. | CPU p50 | CPU p90 | CPU p99 | RSS tepe |
|---|---:|---:|---:|---:|---:|---:|
| çalma | 311 | %41 | %21 | %36 | %712 | 438 MB |
| boşta (sonra) | 20 | %20 | — | — | — | 438 MB |

(%100 = bir çekirdeğin tamamı.) p99'daki %700–1000 tepeler, inference'ın 20 iş parçacığına
yayıldığı kısa patlamalar; ortalama düşük. **Ses olsa da olmasa da analiz sürekli çalışıyor**:
BirdNET sessizliği de 3 saniyelik pencerelerle işliyor, yani yük kuş sayısından bağımsız.

**Pi için çıkarım:** overlap 1.5 ile her 1.5 s'de bir pencere işleniyor; gerçek zamanlı
kalmak için inference'ın 1500 ms'nin altında kalması yeterli. Burada 34 ms, yani ~44 kat
pay var. Pi bu makineden tek çekirdekte birkaç kat, çok çekirdekte daha da yavaş olsa bile
pay büyük. RAM: BirdNET ~440 MB + fugleramme render ~105 MB. **2 GB Pi sınırda ama yeter,
4 GB rahat.** Kesin sayı için Pi'de `birdnet-go benchmark` çalıştırılmalı (Faz 4'ün ilk işi).

## Kararlar ve nedenleri

- **Docker yerine resmi binary:** sudo yok; binary aynı sürüm, aynı model. Pi'de Docker'la
  kurulacak (fugleramme'nin compose'u), burada sadece ölçüm ve zincir testi.
- **Dosya analizi yerine sanal kablo:** komut yok; ayrıca gerçek zamanlı yolu test etmek
  daha değerli.
- **Eşik 0.7 bırakıldı (varsayılan).** Hedef türlerin hepsi 0.73+; misafirlerin en düşüğü
  0.70. Eşiği 0.75'e çekmek İspanyol serçesi tespitlerinin bir kısmını keser ama ev
  serçesinin 0.73'lük tespitini de keser. Gerçek bahçe verisi gelmeden ayarlamaya gerek yok.

## Yan bulgu

`fugleramme-check`'in isim dilleri listesinde Türkçe (`tr`) yok, admin'deki dil seçeneklerinde
de yok. Kuş adları şimdilik bilimsel ya da İngilizce kalacak. Türkçe isim istenirse fugleramme'nin
`names.py` / `languages.py`'ına bakmak gerekecek.
