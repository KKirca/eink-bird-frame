#!/usr/bin/env bash
# audio/wav/ altındaki kayıtları sanal kabloya (PulseAudio null sink) çalar;
# BirdNET-Go onun monitor'unu mikrofon gibi dinler. Bu sırada BirdNET sürecinin
# CPU ve RAM kullanımını saniyede bir örnekler.
#
# Kullanım:  bash scripts/cal-ve-olc.sh [çıktı.csv]
#
# Ön koşul: null sink açık ve BirdNET-Go PULSE_SOURCE=birdnet_kablo.monitor ile
# çalışıyor (notes/faz-1.md'de nasıl başlatıldığı yazıyor).
#
# CPU% top'un tanımıyla (ama /proc'tan hesaplanıyor): 100 = tek çekirdeğin tamamı. 20 çekirdekli makinede
# tavan 2000. Pi'ye taşırken çekirdek başı hız farkını ayrıca hesaba katmak gerek.

set -euo pipefail
cd "$(dirname "$0")/.."

SINK=birdnet_kablo
CSV="${1:-out/olcum.csv}"
mkdir -p "$(dirname "$CSV")"
BOSTA=20   # çalmadan önce ve sonra boşta ölçülen saniye

PID=$(pgrep -f '^[^ ]*birdnet-go serve' | head -1 || true)
[ -n "$PID" ] || { echo "HATA: birdnet-go serve çalışmıyor"; exit 1; }
pactl list short sinks | grep -q "$SINK" || { echo "HATA: $SINK sink'i yok"; exit 1; }

echo "zaman,evre,cpu_yuzde,rss_mb" > "$CSV"
EVREDOSYA=$(mktemp); echo bosta-once > "$EVREDOSYA"

# Örnekleyici: /proc'tan doğrudan okur. top kullanmıyoruz: Türkçe locale'de
# ondalığı virgülle basıyor ve awk bunu yanlış ayrıştırıyor.
# /proc/PID/stat 14. ve 15. alanlar: utime + stime, saat tıkı (CLK_TCK) cinsinden.
# Bir saniyelik fark / CLK_TCK * 100 = o saniyedeki CPU yüzdesi.
ornekle() {
  local hz onceki simdi rss
  hz=$(getconf CLK_TCK)
  onceki=$(awk '{print $14 + $15}' "/proc/$PID/stat")
  while kill -0 "$PID" 2>/dev/null; do
    sleep 1
    simdi=$(awk '{print $14 + $15}' "/proc/$PID/stat")
    rss=$(awk '/^VmRSS/ {print int($2 / 1024)}' "/proc/$PID/status")
    echo "$(date +%T),$(cat "$EVREDOSYA"),$(( (simdi - onceki) * 100 / hz )),$rss" >> "$CSV"
    onceki=$simdi
  done
}
ornekle & ORNEK_PID=$!
trap 'kill $ORNEK_PID 2>/dev/null; rm -f "$EVREDOSYA"' EXIT

echo "boşta ölçülüyor (${BOSTA}s)..."; sleep "$BOSTA"
echo calma > "$EVREDOSYA"
for f in audio/wav/*.wav; do
  echo "çalınıyor: $f"
  paplay --device="$SINK" "$f"
  sleep 3   # kayıtlar arası sessizlik: tespitler birbirine karışmasın
done
echo bosta-sonra > "$EVREDOSYA"
echo "boşta ölçülüyor (${BOSTA}s)..."; sleep "$BOSTA"

LC_ALL=C awk -F, 'NR > 1 { n[$2]++; c[$2] += $3; if ($3 > cm[$2]) cm[$2] = $3; if ($4 > rm[$2]) rm[$2] = $4 }
  END { printf "%-12s %6s %9s %9s %9s\n", "evre", "örnek", "cpu_ort%", "cpu_tepe%", "rss_tepe"
        for (e in n) printf "%-12s %6d %9.1f %9.1f %7d MB\n", e, n[e], c[e] / n[e], cm[e], rm[e] }' "$CSV"
echo "ham veri: $CSV"
