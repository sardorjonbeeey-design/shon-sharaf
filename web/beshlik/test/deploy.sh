#!/bin/sh
# deploy.sh <out folder of build.sh, with wrangler.json> : puts the new game file and the worker online. Needs CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN.
set -e; cd "$1"; K=$(python3 -c "import json;print(json.load(open('wrangler.json'))['kv_namespaces'][0]['id'])"); T=$(sha256sum game.html.gz | cut -c1-16)
curl -s -X PUT -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" -F "metadata={\"tag\":\"$T\"}" -F "value=@game.html.gz;type=application/octet-stream" "https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/storage/kv/namespaces/$K/values/game" | cut -c1-200; echo
npx wrangler deploy
