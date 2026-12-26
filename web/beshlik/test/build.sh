#!/bin/sh
# build.sh <match.html> <out folder>: the match plus the test notice, compressed; put it into the KV key "game" with metadata {"tag": its hash}, then `wrangler deploy`
set -e; D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; cp "$D/worker.js" "$D/schema.sql" "$2/"
python3 - "$1" "$D/inject.js" "$2/game.html.gz" <<'P'
import sys,gzip
h=open(sys.argv[1]).read(); j=open(sys.argv[2]).read(); i=h.rindex('</body>'); open(sys.argv[3],'wb').write(gzip.compress((h[:i]+'<script>'+j+'</script>'+h[i:]).encode(),9,mtime=0))
P
