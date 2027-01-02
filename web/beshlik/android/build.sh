#!/bin/sh
# build.sh <match.html> <work folder> <key.jks> <out.apk> : the Android test app, offline.
# Needs (Ubuntu): aapt apksigner zipalign dalvik-exchange libandroid-23-java and a JDK. The key is never kept in this repository.
set -e; D=$(cd "$(dirname "$0")" && pwd); W=$2; J=/usr/lib/android-sdk/platforms/android-23/android.jar; unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
rm -rf "$W/b"; mkdir -p "$W/b/assets" "$W/b/gen" "$W/b/cls" "$W/b/stub"; python3 - "$1" "$W/b/assets/game.html" <<'E'
import sys;h=open(sys.argv[1]).read();i=h.index('<head>')+6;open(sys.argv[2],'w').write(h[:i]+"<script>window.CLOUD=1;window.API='https://element3v3.zaminfk.workers.dev'</script>"+h[i:])
E
aapt package -f -m -J "$W/b/gen" -M "$D/AndroidManifest.xml" -S "$D/res" -I $J
javac -nowarn -Xlint:-options -source 8 -target 8 -bootclasspath $J -d "$W/b/stub" "$D/stubs/android/webkit/RenderProcessGoneDetail.java"
javac -nowarn -Xlint:-options -source 8 -target 8 -bootclasspath $J -cp "$W/b/stub" -d "$W/b/cls" $(find "$D/src" "$W/b/gen" -name '*.java')
dalvik-exchange --dex --min-sdk-version=24 --output="$W/b/classes.dex" "$W/b/cls"
aapt package -f -M "$D/AndroidManifest.xml" -S "$D/res" -A "$W/b/assets" -I $J -F "$W/b/raw.apk"
(cd "$W/b" && aapt add raw.apk classes.dex >/dev/null)
zipalign -f 4 "$W/b/raw.apk" "$W/b/al.apk"
[ -f "$3" ] || keytool -genkeypair -keystore "$3" -storepass "$(cat "$3.pass")" -alias test -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Rival Ball test"
apksigner sign --ks "$3" --ks-pass "file:$3.pass" --ks-key-alias test --min-sdk-version 24 --out "$4" "$W/b/al.apk"
