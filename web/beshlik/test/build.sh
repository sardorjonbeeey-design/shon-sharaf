#!/bin/sh
# build.sh <match.html> <out folder>: the match plus the test notice, ready for `wrangler deploy`
set -e; D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2/public"; cp "$D/worker.js" "$D/schema.sql" "$2/"
python3 - "$1" "$D/inject.js" "$2/public/game.html" <<'P'
import sys
h=open(sys.argv[1]).read(); j=open(sys.argv[2]).read(); i=h.rindex('</body>'); open(sys.argv[3],'w').write(h[:i]+'<script>'+j+'</script>'+h[i:])
P
