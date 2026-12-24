# eink-bird-frame

Bahçedeki kuşları sesinden tanıyıp, o türün 1800'lerden kalma gravürünü e-ink panele basan bir çerçeve.

[fugleramme](https://github.com/arnegiacomo/fugleramme) üzerine kuruluyor: tespit [BirdNET-Go](https://github.com/tphakala/birdnet-go)'nun, gravür eşleştirme ve sayfa dizimi fugleramme'nin işi. Bu depodaki iş, zinciri çalışır hale getirmek ve **panel sürücüsünü kendim yazmak.**

Bu bir derleme günlüğü. Her faz tamamlandıkça tikleniyor.

---

## Durum

| Faz | Konu | Donanım | Durum |
|:---:|---|:---:|:---:|
| 0 | Kurulum ve ilk çıktı | — | ☑ |
| 1 | Gerçek tespit zinciri, mikrofonsuz | — | ☑ |
| 2 | Panel soyutlama katmanı | — | ☑ |
| 3 | Donanım araştırması ve sipariş kararı | — | ◐ araştırma |
| — | **🛑 Buradan sonrası satın alma gerektiriyor** | | |
| 4 | Pi kurulumu ve ilk SPI teması | Pi + panel | ☐ |
| 5 | Gerçek panel backend'i | Pi + panel | ☐ |
| 6 | Çerçeve, servis, duvara asma | + çerçeve | ☐ |

**Zaman bütçesi:** 0-3 arası ~3 hafta, haftada ~5 saat.

---

## Faz 0 — Kurulum ve ilk çıktı

**Hedef:** fugleramme'yi kendi makinemde, sahte veriyle çalışır görmek. Elimde güncellenen bir PNG olması.

- [x] `uv` kurulu mu, değilse kur
- [x] fugleramme'yi klonla, `uv sync` çalıştır (v1.0.0)
- [x] Sahte detector'ı başlat (`fugleramme-fake-detector`)
- [x] Servisi başlat (`fugleramme-dev`), `localhost:8080` kiosk'u aç
- [x] `/admin` sayfasını gez — hangi ayarlar var, mod seçenekleri ne
- [x] `--preview` ile tek seferlik PNG üret, dosyayı aç (komut: `fugleramme-frame --preview`)

**Öğrenilecek:** Projenin veri akışı. Detector nereden okunuyor, hangi ayar neyi değiştiriyor, render ne kadar sürüyor.

**Çıktı:** Diskte bir PNG. Bundan sonraki her şey bu PNG'yi panele götürmekle ilgili.

**Notlar:** `notes/faz-0.md`

---

## Faz 1 — Gerçek tespit zinciri, mikrofonsuz

**Hedef:** Sahte detector'ı atıp gerçek BirdNET-Go'yu devreye almak — mikrofon satın almadan.

Kayıtlı kuş seslerini PulseAudio sanal kablosuna çalıp BirdNET-Go'ya mikrofon girişi gibi dinleterek gerçek tespit üretebilirim (çevrimdışı dosya analizi bu sürümde kaldırılmış). Mikrofon sadece sesi *toplama* işi; zincirin geri kalanı mikrofondan bağımsız.

- [x] BirdNET-Go'yu ayağa kaldır (Docker yerine resmi binary — sudo yok)
- [x] ~~Dosya/dizin analizi komutunu bul~~ — bu sürümde kaldırılmış; yerine PulseAudio sanal kablo
- [x] [xeno-canto](https://xeno-canto.org/)'dan Türkiye kayıtları indir — serçe, karatavuk, saksağan, baştankara, kumru ile başla
- [x] Kayıtları analiz ettir, tespitlerin veritabanına düştüğünü doğrula
- [x] fugleramme'yi sahte yerine gerçek detector'a bağla (aynı port, `:8090`)
- [x] `fugleramme-check` ile detector'ın beklenen her şeyi döndürdüğünü doğrula
- [x] **Ölç:** analiz sırasında CPU ve RAM kullanımı ne? Bu veri Faz 3'te Pi modelini seçerken lazım olacak.

**Öğrenilecek:** BirdNET'in güven eşiği (confidence threshold) nasıl çalışıyor, yanlış pozitifler nasıl görünüyor, sınıflandırma ne kadar pahalı.

**Çıktı:** Gerçek tespitlerle dolu bir sayfa + Pi kararı için somut ölçüm.

**Notlar:** `notes/faz-1.md`

---

## Faz 2 — Panel soyutlama katmanı

**Projenin asıl öğrenme kısmı burası.** Henüz sahip olmadığım panelin göstereceği görüntüyü, yazılımda üretiyorum.

**Hedef:** PNG'yi alıp bir panelin tam olarak basacağı hale getiren kodu yazmak, çıktıyı dosyaya basmak. Donanım gelince sadece arka uç değişecek, üst katman değişmeyecek.

- [x] Aday panellerin parametrelerini çıkar: çözünürlük, renk paleti (kaç renk, hangi RGB değerleri), arayüz, yenileme süresi
- [x] Bu parametreleri tek bir "panel profili" olarak kodla
- [x] Ölçekleme yaz: PNG'yi panelin en-boy oranına oturt — kırpma değil, kenar boşluğu
- [x] fugleramme'nin `render/dither.py`'ını oku (v1.0.0'da 93 satır), ne yaptığını anla
- [x] Kendi dithering'ini yaz: Floyd–Steinberg hata yayılımı, hedef palete kuantalama
- [x] Çıktıyı PNG olarak kaydet — "sanal panel"
- [x] Orijinal ile sanal panel çıktısını yan yana karşılaştır, kayıp nerede?
- [x] Arka ucu değiştirilebilir yap: `FileBackend` şimdi, `SpiBackend` Faz 5'te
- [x] Piksel başına 4 bit paketleme yaz, fugleramme'nin `e6.py` çıktısıyla bayt bayt karşılaştır

**Öğrenilecek:** Renk kuantalama, hata yayılımı, e-ink'in neden sınırlı paleti olduğu, donanım soyutlaması. Hepsi doğrudan EE konusu.

**Çıktı:** Panel modülü, dosya arka ucuyla çalışır durumda. Donanım gelmeden önce yazılım tarafı biter.

**Notlar:** `notes/faz-2.md` — adım adım plan: `notes/durum-raporu.md`

---

## Faz 3 — Donanım araştırması ve sipariş kararı

**Hedef:** Ne alacağıma karar vermek. Faz 1'in ölçümü ve Faz 2'nin panel profilleri bu kararı besliyor.

- [x] Mimari: panel SPI ile doğrudan Pi'ye bağlı, sürücü Python'da; BirdNET de Pi'de
- [ ] Kart: Zero 2 W (BirdNET dizüstünde) mı, Pi 5 4 GB (tek kutu) mı
- [x] Türkiye'de temin edilebilen e-ink modülleri tara (Robot Sepeti, SAMM Market, Amazon.com.tr) — fiyat, stok, çözünürlük, renk sayısı
- [x] Yurt dışı seçeneği: gümrük sonrası SAMM'a göre avantajı yok
- [x] Mikrofon: önce dizüstününki, yetmezse BOYA BY-M1 + USB ses kartı
- [x] Toplam bütçeyi çıkar: ekonomik ~10.200 TL, tek kutu ~17.700 TL
- [ ] Karar ver
- [ ] Sipariş ver

**Çıktı:** Yolda olan bir kutu.

**Notlar:** `notes/faz-3.md`

---

## 🛑 Donanım duvarı

Yukarıdaki dört faz sıfır lira. Aşağısı kutuyu bekliyor.

---

## Faz 4 — Pi kurulumu ve ilk SPI teması

- [ ] Raspberry Pi OS yaz, SSH ile bağlan
- [ ] SPI'ı etkinleştir, pin eşlemesini çıkar
- [ ] Panelin üretici örnek kodunu çalıştır — ekranda *herhangi bir şey* göster
- [ ] Yenileme süresini ölç, busy pin'in ne işe yaradığını gör

**Beklenti:** Bu faz büyük ihtimalle tamamen hata ayıklamaya gidecek. Normal.

---

## Faz 5 — Gerçek panel backend'i

- [ ] Faz 2'nin `SpiBackend`'ini yaz
- [ ] Sanal panel çıktısıyla gerçek panel çıktısını karşılaştır — palet tahminim doğru muydu?
- [ ] Yenileme sıklığını ayarla (e-ink ömrü sınırlı, gereksiz yenileme yapma)

---

## Faz 6 — Çerçeve, servis, duvara asma

- [ ] systemd servisi, açılışta otomatik başlasın
- [ ] Çerçeve, paspartu kesimi, havalandırma
- [ ] Duvara as

---

## Kaynaklar

- [fugleramme](https://github.com/arnegiacomo/fugleramme) — MIT, görseller CC BY-SA 4.0
- [BirdNET-Go](https://github.com/tphakala/birdnet-go) — CC BY-NC-SA 4.0, ticari kullanım yok
- [xeno-canto](https://xeno-canto.org/) — test için kuş sesi kayıtları
