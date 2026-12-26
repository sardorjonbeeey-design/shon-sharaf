#!/bin/sh
# deploy.sh <out folder of build.sh, with wrangler.json> : puts the game file, the icons and the worker online. Needs CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN.
set -e; D=$(cd "$(dirname "$0")" && pwd); cd "$1"; K=$(python3 -c "import json;print(json.load(open('wrangler.json'))['kv_namespaces'][0]['id'])"); T=$(sha256sum game.html.gz | cut -c1-16)
put(){ curl -s -X PUT -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" -F "metadata={\"tag\":\"$3\"}" -F "value=@$2;type=application/octet-stream" "https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/storage/kv/namespaces/$K/values/$1" | python3 -c "import json,sys; d=json.load(sys.stdin); print('$1','stored' if d['success'] else d['errors']); sys.exit(not d['success'])"; }
put icon-192.png "$D/icon/icon-192.png" 1; put icon-512.png "$D/icon/icon-512.png" 1; put icon-mask.png "$D/icon/icon-mask.png" 1; for f in p/*.bin; do put "p%2F$(basename "$f")" "$f" 1; done
npx wrangler d1 execute DB --remote --yes --file schema.sql >/dev/null && echo tables ok; npx wrangler deploy; put game game.html.gz "$T"
