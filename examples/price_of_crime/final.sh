#!/bin/bash
# final.sh [parts...]: draw every frame at 1080x1920 (4 at a time; safe to run again: it only draws what is missing)
cd "$(dirname "$0")/../.."; W=bounce/clips/price_of_crime/web; [ $# = 0 ] && set -- s01 s02 s03 s04 s05a s05b s06 s07 s08a s08b s09 s10 s11 s12
# each part in 3 slices so all processors stay busy
for p in "$@"; do n=$(python3 -c "import json;print(len(json.load(open('$W/$p.json'))['frames']))"); for k in 0 1 2; do echo "$p $(python3 -c "print(','.join(map(str,range($n*$k//3+1,$n*($k+1)//3+1))))")"; done; done | xargs -P 4 -L 1 sh -c "node bounce/render/web/render.js $W/\$0.json $W/hd_\$0 --res 1080x1920 --skip --frames \$1 2>&1 | grep -v setup | sed \"s/^/\$0: /\""
