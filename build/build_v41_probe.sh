#!/bin/bash
# Build V4.1 + skillmax-probe (read-only). Base = original V4.1 IPA.
set -euo pipefail
ROOT="/Users/erdd/dsh-yys"
B="$ROOT/build"
W="$B/work_probe"
ID="10F6A2197387AC48F454D9298B246C76DFA9EC3C"
BASE="$B/output/暴击测试_V4.1_iPad_八项属性优化.ipa"
OUT="$B/output/暴击测试_V4.1_iPad_技能探测.ipa"

rm -rf "$W"; mkdir -p "$W"; cd "$W"

echo "[1] 解包"
unzip -q "$BASE" -d unpacked
APP="unpacked/Payload/client.app"
FW="$APP/Frameworks/LocalTrialStartup.framework"
PAY="$FW/payload"

echo "[2] 换入探测 payload"
cp "$B/output/restore_coordinator.py" "$PAY/restore_coordinator.py"
cp "$B/output/settings.seed.json" "$PAY/settings.seed.json"
cp "$B/skillmax_probe.py" "$PAY/skillmax_probe.py"
cp "$B/skillmax_runtime.py" "$PAY/skillmax_runtime.py"
chmod 644 "$PAY"/*
ls -la "$PAY"

echo "[3] 重签"
codesign -d --entitlements :- "$APP" > ents.plist 2>/dev/null
codesign --force --sign "$ID" --timestamp=none "$FW"
codesign --force --sign "$ID" --timestamp=none --entitlements ents.plist "$APP"
codesign --verify --strict --verbose=2 "$APP" 2>&1 | tail -2

echo "[4] 打包"
rm -f "$OUT"
( cd unpacked && zip -0 -qry "$OUT" Payload )
echo "sha256 = $(shasum -a 256 "$OUT" | cut -d' ' -f1)"
echo "BUILD_OK"
