#!/usr/bin/env bash
set -euo pipefail

mkdir -p "appium-automation/Test Results/Logs"

echo "=== ADB Devices & Chrome Package Check ==="
adb devices
adb shell pm list packages | grep -iE "chrome|webview" || true

nohup python backend/main.py 8000 > /tmp/fastapi_mobile.log 2>&1 </dev/null &
API_PID=$!
for i in $(seq 1 30); do
  if curl -sf http://127.0.0.1:8000/api/health >/dev/null; then
    echo "FastAPI healthy after ${i}s"
    break
  fi
  sleep 1
done

nohup appium --address 127.0.0.1 --port 4723 --allow-insecure=uiautomator2:chromedriver_autodownload > /tmp/appium.log 2>&1 </dev/null &
APPIUM_PID=$!
for i in $(seq 1 30); do
  if curl -sf http://127.0.0.1:4723/status >/dev/null; then
    echo "Appium server healthy after ${i}s"
    break
  fi
  sleep 1
done

export BASE_URL="http://10.0.2.2:8000/"
export API_BASE_URL="http://127.0.0.1:8000"
export APPIUM_SERVER_URL="http://127.0.0.1:4723"
export ANDROID_VERSION="13"
export ANDROID_DEVICE_NAME="Pixel 6 Emulator (API 33)"

EXIT_CODE=0
python appium-automation/runners/run_appium_suite.py || EXIT_CODE=$?

timeout 10 adb logcat -d > "appium-automation/Test Results/Logs/android-logcat.log" 2>/dev/null || true

echo "=== Appium Server Log (tail) ==="
tail -n 60 /tmp/appium.log || true
echo "=== FastAPI Server Log (tail) ==="
tail -n 30 /tmp/fastapi_mobile.log || true

kill "$APPIUM_PID" "$API_PID" 2>/dev/null || true
exit "$EXIT_CODE"
