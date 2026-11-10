#!/bin/zsh
# usage: file_download.sh <lecture-number> <index 0-4> "<course folder>"
# Chrome fallback helper. After "Download anyway" is clicked, waits for the single
# finished .mp4 in ~/Downloads and files it as L<NN>_<part>.mp4 in the course folder.
# Index order: 0 intro, 1 summary, 2 topic1, 3 topic2, 4 topic3. The Drive-provided
# name is only logged (it varies: "Lesson 3 sum .mp4", "4.5 .mp4", ...).
L=$(printf "%02d" "$1")
case "$2" in
  0) part="1_intro" ;; 1) part="5_summary" ;; 2) part="2_topic1" ;;
  3) part="3_topic2" ;; 4) part="4_topic3" ;; *) echo "BAD INDEX"; exit 9 ;;
esac
DEST="$3"
[ -d "$DEST" ] || { echo "no such folder: $DEST"; exit 1; }
cd "$HOME/Downloads" || exit 1
for i in $(seq 1 30); do ls | grep -qiE 'crdownload|\.mp4$' && break; sleep 3; done
sleep 3
for i in $(seq 1 110); do ls | grep -q crdownload || break; sleep 5; done
sleep 3
ls | grep -q crdownload && { echo "STILL DOWNLOADING"; exit 2; }
n=$(ls | grep -ic '\.mp4$')
[ "$n" = 1 ] || { echo "EXPECTED 1 mp4, found $n"; ls -la | grep -i '\.mp4$'; exit 3; }
f=$(ls | grep -i '\.mp4$')
target="$DEST/L${L}_${part}.mp4"
[ -e "$target" ] && { echo "TARGET EXISTS: $target (left '$f' in Downloads)"; exit 5; }
mv "$f" "$target" && echo "filed: '$f' -> $(basename "$target") ($(du -h "$target" | cut -f1))"
