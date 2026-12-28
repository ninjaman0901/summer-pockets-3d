#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
key=${1:-ao}
f=proof/torii/空门苍_山路跨集核对.pdf
if [ "$key" == lane ];then f=proof/torii/L版_推箱长街与两端坡地.pdf;fi
d=/tmp/Lmaster
mkdir -p "$d"
pdfinfo "$f" |grep -E '^Pages:|^File size'
pdftotext -layout "$f" "$d/$key.txt"
pdftoppm -scale-to 575 -jpeg -jpegopt quality=93 "$f" "$d/check$key"
magick montage "$d"/check"$key"-*.jpg -tile 3x -geometry '310x440+3+3' -background '#ddd' "$d/$key-check.jpg"
head -n 6 "$d/$key.txt"
