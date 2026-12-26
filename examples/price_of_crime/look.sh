#!/bin/bash
# look.sh <step> <res> <parts...>: draw every <step>th frame of the parts (4 at a time) and make a contact sheet for each
cd "$(dirname "$0")/../.."; W=bounce/clips/price_of_crime/web; step=$1; res=$2; shift 2
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "rm -rf $W/look_{}; timeout 900 node bounce/render/web/render.js $W/{}.json $W/look_{} --res $res --step $step 2>&1 | cut -c1-300 | sed 's/^/{}: /'"
