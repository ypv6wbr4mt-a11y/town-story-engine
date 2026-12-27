#!/bin/bash
# people.sh [parts]: is anybody standing inside anybody else? (every 6th frame of every part with people)
cd "$(dirname "$0")/../.."; W=bounce/clips/first_magic/web; [ $# = 0 ] && set -- s1b s1d s1e s2 s3a s3b s3c s4b s4d s5c s6b
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "node bounce/render/web/render.js $W/{}.json /tmp/none --res 90x160 --step 6 --people 2>&1 | grep -v setup | sed 's/^/{}: /'"
