#!/bin/sh
# try.sh <work folder> <picture folder> : starts the app on a simulated iPhone 16 and takes pictures
set -e; D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; sh "$D/build.sh" iphonesimulator "$1"
xcrun simctl list runtimes | tail -5; xcrun simctl list devices available | grep "iPhone 16" || true
R=$(xcrun simctl list runtimes -j | python3 -c "import json,sys;print([r['identifier'] for r in json.load(sys.stdin)['runtimes'] if r['isAvailable'] and r['platform']=='iOS'][-1])")
U=$(xcrun simctl create RB com.apple.CoreSimulator.SimDeviceType.iPhone-16 "$R"); xcrun simctl boot $U; xcrun simctl bootstatus $U -b | tail -1
codesign -s - --force "$1/Payload/RivalBall.app"; xcrun simctl install $U "$1/Payload/RivalBall.app"; xcrun simctl launch $U com.rivalball.game
for i in 1 2 3; do sleep 22; xcrun simctl io $U screenshot "$2/s$i.png"; done
xcrun simctl spawn $U launchctl list | grep rivalball && echo "still running"
xcrun simctl terminate $U com.rivalball.game; sleep 2; xcrun simctl io $U screenshot "$2/home.png"; xcrun simctl launch $U com.rivalball.game; sleep 12; xcrun simctl io $U screenshot "$2/again.png"; ls -t ~/Library/Logs/DiagnosticReports 2>/dev/null | grep -i rival || echo "no crash reports"
