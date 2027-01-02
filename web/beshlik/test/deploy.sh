#!/bin/sh
# deploy.sh <out folder of build.sh, with wrangler.json> : puts the game file, the icons and the worker online. Needs CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN.
set -e; D=$(cd "$(dirname "$0")" && pwd); cd "$1"; K=$(python3 -c "import json;print(json.load(open('wrangler.json'))['kv_namespaces'][0]['id'])"); T=$(sha256sum game.html.gz | cut -c1-16)
put(){ curl -s -X PUT -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" -F "metadata={\"tag\":\"$3\"}" -F "value=@$2;type=application/octet-stream" "https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/storage/kv/namespaces/$K/values/$1" | python3 -c "import json,sys; d=json.load(sys.stdin); print('$1','stored' if d['success'] else d['errors']); sys.exit(not d['success'])"; }
put icon-192.png "$D/icon/icon-192.png" 1; put icon-512.png "$D/icon/icon-512.png" 1; put icon-mask.png "$D/icon/icon-mask.png" 1; put bot-hello.jpg "$D/bot/hello.jpg" 1; for f in p/*; do put "p%2F$(basename "$f")" "$f" 1; done
npx wrangler d1 execute DB --remote --yes --file schema.sql >/dev/null && echo tables ok; npx wrangler deploy
# new files need up to a minute to be everywhere: the page changes to the new version only when all of them answer
sleep 60; U=${GAME_URL:-https://element3v3.zaminfk.workers.dev}; for i in 1 2 3 4 5 6; do M=0; for f in p/*; do [ "$(curl -s -o /dev/null -w '%{http_code}' "$U/$f")" = 200 ] || M=$((M+1)); done; echo "files missing: $M"; [ $M = 0 ] && break; sleep 20; done; [ $M = 0 ]
put game game.html.gz "$T"
