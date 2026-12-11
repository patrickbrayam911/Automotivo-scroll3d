#!/bin/bash
# Go Imports — process whatever raw generations exist into site assets + handoff frames.
# Idempotent: run it after every batch you download. Usage:
#   bash tools/process.sh            # reads work/raw/
#
# Expected raw file names (see prompts.md):
#   still_<id>.png
#   dive_<id>.mp4      dive_<id>_m.mp4          (desktop 16:9 / mobile 9:16)
#   conn_<i>.mp4       conn_<i>_m.mp4           (i = 1..5)
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RAW="${RAW:-$ROOT/work/raw}"
case "$RAW" in /*) ;; *) RAW="$ROOT/$RAW" ;; esac
FR="$ROOT/work/frames"; CV="$ROOT/work/canvas"; A="$ROOT/site/assets"
mkdir -p "$FR" "$CV" "$A/vid"
PY="python3 -I $ROOT/tools/stills.py"
IDS=(showroom testdrive oficina consultoria entrega finale)

newer() { [ ! -f "$2" ] || [ "$1" -nt "$2" ]; }   # src newer than dst (or dst missing)

enc() {  # desktop: 960 wide, crf 23, GOP 4. Até 11/12 era all-intra (GOP 1, ~4,8 MB por
         # mergulho): leve para decodificar, mas pesado para baixar; em 4G 10 de 11 cenas
         # chegavam sem vídeo. GOP 4 corta pela metade (40 -> 20 MB) sem diferença visível.
  ffmpeg -v error -y -i "$1" -an -vf "scale=960:-2,unsharp=5:5:0.8:5:5:0.0" \
    -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p \
    -g 4 -keyint_min 4 -sc_threshold 0 -movflags +faststart "$2" && echo "  enc  $(basename "$2")"
}
encm() { # mobile: 720 wide portrait, crf 26, GOP 4 (crf 23 até 11/12; 25 -> 18 MB)
  ffmpeg -v error -y -i "$1" -an -vf "scale=720:-2,unsharp=5:5:0.6:5:5:0.0" \
    -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p \
    -g 4 -keyint_min 4 -sc_threshold 0 -movflags +faststart "$2" && echo "  encm $(basename "$2")"
}
frames() { # video prefix  -> prefix_first.png / prefix_last.png
  ffmpeg -v error -y -ss 0 -i "$1" -frames:v 1 "$2_first.png"
  ffmpeg -v error -y -sseof -0.15 -i "$1" -frames:v 1 "$2_last.png"
  echo "  frames $(basename "$2")_{first,last}.png"
}

echo "RAW = $RAW"
missing=()
for id in "${IDS[@]}"; do
  s="$RAW/still_$id.png"
  if [ -f "$s" ]; then
    newer "$s" "$A/$id.webp"   && $PY webp   "$s" "$A/$id.webp"  && echo "  webp $id.webp"
    newer "$s" "$CV/${id}_m.png" && $PY canvas "$s" "$CV/${id}_m.png" && echo "  canvas ${id}_m.png"
  else missing+=("still_$id.png"); fi

  d="$RAW/dive_$id.mp4"
  if [ -f "$d" ]; then
    newer "$d" "$A/vid/$id.mp4" && { frames "$d" "$FR/$id"; enc "$d" "$A/vid/$id.mp4"; }
  else missing+=("dive_$id.mp4"); fi

  m="$RAW/dive_${id}_m.mp4"
  if [ -f "$m" ]; then
    if newer "$m" "$A/vid/$id-m.mp4"; then
      frames "$m" "$FR/${id}_m"; encm "$m" "$A/vid/$id-m.mp4"
      $PY frame2webp "$FR/${id}_m_first.png" "$A/$id-m.webp" && echo "  poster $id-m.webp"
    fi
  else missing+=("dive_${id}_m.mp4"); fi
done

for i in 1 2 3 4 5; do
  c="$RAW/conn_$i.mp4"
  if [ -f "$c" ]; then newer "$c" "$A/vid/conn$i.mp4" && enc "$c" "$A/vid/conn$i.mp4"
  else missing+=("conn_$i.mp4"); fi
  c="$RAW/conn_${i}_m.mp4"
  if [ -f "$c" ]; then newer "$c" "$A/vid/conn$i-m.mp4" && encm "$c" "$A/vid/conn$i-m.mp4"
  else missing+=("conn_${i}_m.mp4"); fi
done

echo
if [ ${#missing[@]} -eq 0 ]; then echo "Tudo presente."; else
  echo "Faltando em $(basename "$RAW")/ (${#missing[@]}):"; printf '  - %s\n' "${missing[@]}"; fi
echo
echo "Quadros para os conectores (work/frames/):"
for i in 1 2 3 4 5; do
  a=${IDS[$((i-1))]}; b=${IDS[$i]}
  for sfx in "" "_m"; do
    s="$FR/${a}${sfx}_last.png"; e="$FR/${b}${sfx}_first.png"
    if [ -f "$s" ] && [ -f "$e" ]; then st=pronto; else st="aguardando dives"; fi
    echo "  conn_${i}${sfx}: ${a}${sfx}_last.png -> ${b}${sfx}_first.png  [$st]"
  done
done
