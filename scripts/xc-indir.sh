#!/usr/bin/env bash
# xeno-canto'dan test kayıtları indirir: tür başına N kayıt, önce Türkiye.
#
# Kullanım:  bash scripts/xc-indir.sh [tür başına kayıt sayısı, varsayılan 2]
#
# Neden web araması: API v3 hesap anahtarı istiyor (v2 kapandı). Arama sayfası
# anahtarsız açık; oradan kayıt ID'lerini alıp /ID/download ile indiriyoruz.
# Siteyi yormamak için istekler arasında bekleniyor.

set -euo pipefail
cd "$(dirname "$0")/.."

N="${1:-2}"
OUT=audio
mkdir -p "$OUT"

# "Latince ad|dosya adı öneki". Faz 1 planındaki beş tür.
# Sorguya xeno-canto etiketi eklenebilir (type:song gibi).
TURLER=(
  "passer domesticus|serce"
  "turdus merula|karatavuk"
  "pica pica|saksagan"
  "parus major type:song|bastankara"   # ilk denemede yavru dilenme sesi gelmişti
  "streptopelia decaocto|kumru"
)

ara() {  # $1: sorgu -> satır satır kayıt ID'leri
  curl -fsS "https://xeno-canto.org/explore?query=$(printf %s "$1" | sed 's/ /+/g; s/:/%3A/g')" \
    | { grep -oE '/[0-9]+/download' || true; } | grep -oE '[0-9]+' | awk '!g[$0]++' || true
}

for satir in "${TURLER[@]}"; do
  tur="${satir%%|*}"; ad="${satir##*|}"
  # Önce Türkiye + A kalite, yetmezse Türkiye, yetmezse her yer + A kalite.
  ids=$( { ara "$tur cnt:turkey q:A"; ara "$tur cnt:turkey"; ara "$tur q:A"; } | awk '!g[$0]++' | head -n "$N")
  for id in $ids; do
    taban="$OUT/${ad}-XC${id}"
    if compgen -G "$taban.*" >/dev/null; then echo "var: $taban"; continue; fi
    echo "indiriliyor: $tur XC$id"
    curl -fsSL -o "$taban.indir" "https://xeno-canto.org/${id}/download"
    # xeno-canto kaydedicinin yüklediği orijinali verir: mp3 de olabilir wav da.
    case "$(file -b "$taban.indir")" in
      *WAVE*) mv "$taban.indir" "$taban.wav" ;;
      *FLAC*) mv "$taban.indir" "$taban.flac" ;;
      *)      mv "$taban.indir" "$taban.mp3" ;;
    esac
    sleep 2
  done
done
ls -la "$OUT"
