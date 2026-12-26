#!/bin/sh
# build.sh <iphoneos|iphonesimulator> <out folder> : the iPhone app from match/match.html, without a signature. GitHub does not hold match.html, so there probe.html goes in and add_game.py puts the game in afterwards. Needs a Mac with Xcode (see .github/workflows/rival-ball-ios.yml).
set -e; D=$(cd "$(dirname "$0")" && pwd); P=$1; O=$2; A="$O/Payload/RivalBall.app"; rm -rf "$O"; mkdir -p "$A" "$O/x.xcassets/AppIcon.appiconset"
[ "$P" = iphoneos ] && T=arm64-apple-ios16.0 || T=arm64-apple-ios16.0-simulator
xcrun -sdk "$P" clang -target $T -fobjc-arc -Os -Wall -framework UIKit -framework WebKit -framework Foundation "$D/main.m" -o "$A/RivalBall"
G="$D/../match/match.html"; [ -f "$G" ] || G="$D/probe.html"; cp "$G" "$A/game.html"; cp "$D/Info.plist" "$A/Info.plist"
sips -z 1024 1024 "$D/../brand/final_icon.png" --out "$O/x.xcassets/AppIcon.appiconset/i.png" >/dev/null
echo '{"images":[{"filename":"i.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}' > "$O/x.xcassets/AppIcon.appiconset/Contents.json"; echo '{"info":{"author":"xcode","version":1}}' > "$O/x.xcassets/Contents.json"
xcrun actool "$O/x.xcassets" --compile "$A" --platform "$P" --minimum-deployment-target 16.0 --app-icon AppIcon --target-device iphone --target-device ipad --output-partial-info-plist "$O/icon.plist" >/dev/null
/usr/libexec/PlistBuddy -c "Merge $O/icon.plist" -c "Add :CFBundleSupportedPlatforms array" -c "Add :CFBundleSupportedPlatforms:0 string $([ "$P" = iphoneos ] && echo iPhoneOS || echo iPhoneSimulator)" "$A/Info.plist"
plutil -convert binary1 "$A/Info.plist"; printf 'APPL????' > "$A/PkgInfo"; ls -la "$A"
[ "$P" = iphoneos ] && (cd "$O" && zip -qry RivalBall-iPhone.ipa Payload) || true
