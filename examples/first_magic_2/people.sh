#!/bin/bash
# people.sh [parts]: is anybody standing inside anybody else? (every 6th frame of every part with people)
cd "$(dirname "$0")/../.."; W=bounce/clips/first_magic_2/web; [ $# = 0 ] && set -- s1b s1e s1f s2a s2b s3a s3b s4a s4c s4d s4e s4f s5a s5c s5e s5f s6a s6c
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "node bounce/render/web/render.js $W/{}.json /tmp/none --res 90x160 --step 6 --people 2>&1 | grep -v setup | sed 's/^/{}: /'"
