#!/bin/bash
# look.sh <frames per shot> <res> <parts...>: a quick look: a few pictures of every shot, on one sheet per part (look_<part>.jpg)
cd "$(dirname "$0")/../.."; W=bounce/clips/first_magic_2/web; export N=$1 RES=$2; shift 2; [ $# = 0 ] && set -- $(ls $W/*.json | xargs -n1 basename | sed 's/.json//')
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "rm -rf $W/look_{}; F=\$(python3 examples/first_magic_2/pick.py $W/{}.json \$N); timeout 1500 node bounce/render/web/render.js $W/{}.json $W/look_{} --res \$RES --frames \$F 2>&1 | cut -c1-700 | sed 's/^/{}: /'; python3 examples/first_magic_2/pick.py --sheet $W/look_{}"
