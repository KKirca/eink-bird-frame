#!/usr/bin/env bash
# BirdNET-Go'yu mikrofonsuz, "sanal kablo" ile başlatır.
#
# Kullanım:  bash scripts/birdnet-baslat.sh
# Durdurmak: pkill -f '[b]irdnet-go serve'
#
# Düzen (ayrıntı: notes/faz-1.md):
#   ~/birdnet-go/app/   resmi linux-amd64 sürümü (binary + .so'lar), Docker yok
#   ~/birdnet-go/run/   çalışma dizini: config.yaml, birdnet.db, clips/, logs/
#
# Sanal kablo: PulseAudio null sink. Ona çalınan ses, monitor kaynağından
# mikrofon girişi gibi okunur. PULSE_SOURCE yalnızca bu süreç için kaynağı seçer;
# sistemin varsayılan mikrofonu değişmez. Sink yeniden başlatmada kaybolur.

set -euo pipefail
SINK=birdnet_kablo
APP="$HOME/birdnet-go/app"
RUN="$HOME/birdnet-go/run"

pactl list short sinks | grep -q "$SINK" \
  || pactl load-module module-null-sink sink_name="$SINK" sink_properties=device.description=BirdNET-kablo >/dev/null

if pgrep -f '^[^ ]*birdnet-go serve' >/dev/null; then echo "zaten çalışıyor"; exit 0; fi

cd "$RUN"
PULSE_SOURCE="$SINK.monitor" LD_LIBRARY_PATH="$APP" \
  nohup "$APP/birdnet-go" serve -c "$RUN/config.yaml" > "$RUN/stdout.log" 2>&1 &

for i in $(seq 1 60); do
  curl -fsS -o /dev/null http://127.0.0.1:8090/api/v2/health 2>/dev/null && { echo "BirdNET-Go hazır: http://127.0.0.1:8090"; exit 0; }
  sleep 1
done
echo "HATA: açılmadı, bkz. $RUN/stdout.log"; exit 1
