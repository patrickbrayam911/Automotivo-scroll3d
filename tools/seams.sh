#!/bin/bash
# Mede as 10 emendas (desktop e mobile) direto nos vídeos publicados em site/assets/vid:
# último quadro do mergulho vs 1º do conector, e último do conector vs 1º do próximo mergulho.
# Calibração da skill scroll-world (Step 8): numa emenda boa, 18–25 dB é normal (detalhe que
# cintila); abaixo de 18 dB, abra os quadros lado a lado e confira a composição.
# Uso: bash tools/seams.sh        (precisa de ffmpeg no PATH)
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; V="$ROOT/site/assets/vid"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
IDS=(showroom testdrive oficina consultoria entrega finale)
first() { ffmpeg -v error -y -i "$1" -frames:v 1 "$2"; }
last()  { ffmpeg -v error -y -sseof -0.1 -i "$1" -frames:v 1 -update 1 "$2"; }
psnr()  { ffmpeg -i "$1" -i "$2" -lavfi psnr -f null - 2>&1 | sed -n 's/.*average:\([0-9.inf]*\).*/\1/p'; }
flag()  { awk -v d="$1" 'BEGIN { printf "%5.1f dB%s", d, (d < 18 ? "  <- conferir" : "") }'; }
bad=0
for sfx in "" "-m"; do
  echo "${sfx:-desktop}" | sed 's/^-m$/mobile/'
  for i in 1 2 3 4 5; do
    a=${IDS[$((i-1))]}; b=${IDS[$i]}
    last  "$V/$a$sfx.mp4"     "$T/a.png"; first "$V/conn$i$sfx.mp4" "$T/c0.png"
    last  "$V/conn$i$sfx.mp4" "$T/c1.png"; first "$V/$b$sfx.mp4"     "$T/b.png"
    p1=$(psnr "$T/a.png" "$T/c0.png"); p2=$(psnr "$T/c1.png" "$T/b.png")
    printf '  %-12s -> conn%d  %s\n' "$a" "$i" "$(flag "$p1")"
    printf '  conn%d -> %-12s  %s\n' "$i" "$b" "$(flag "$p2")"
    for p in $p1 $p2; do awk -v d="$p" 'BEGIN{exit !(d<18)}' && bad=$((bad+1)); done
  done
done
echo; [ $bad -eq 0 ] && echo "Todas as emendas >= 18 dB." || echo "$bad emenda(s) abaixo de 18 dB: confira a composição."
