import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT_DIR / "Test Results"
EXCEL_DIR = RESULTS_DIR / "Excel"
HTML_DIR = RESULTS_DIR / "HTML"
JSON_DIR = RESULTS_DIR / "JSON"
SCREENSHOTS_DIR = RESULTS_DIR / "Screenshots"
LOGS_DIR = RESULTS_DIR / "Logs"
SUMMARY_DIR = RESULTS_DIR / "Summary"
RESOURCES_DIR = ROOT_DIR / "resources"

APPIUM_SERVER_URL = os.getenv("APPIUM_SERVER_URL", "http://127.0.0.1:4723")
BASE_URL = os.getenv("BASE_URL", "http://10.0.2.2:8000/").rstrip("/") + "/"
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
PLATFORM_NAME = os.getenv("ANDROID_PLATFORM", "Android")
ANDROID_VERSION = os.getenv("ANDROID_VERSION", "13")
DEVICE_NAME = os.getenv("ANDROID_DEVICE_NAME", "Android Emulator")
EXPLICIT_WAIT_SEC = int(os.getenv("APPIUM_EXPLICIT_WAIT", "15"))
MAX_RETRIES = int(os.getenv("APPIUM_MAX_RETRIES", "1"))
MIN_PASS_PERCENTAGE = float(os.getenv("MIN_PASS_PERCENTAGE", "95"))

BUILD_NUMBER = os.getenv("GITHUB_RUN_NUMBER", "local")
COMMIT_SHA = os.getenv("GITHUB_SHA", "local")
BRANCH_NAME = os.getenv("GITHUB_REF_NAME", "main")
APP_VERSION = os.getenv("APP_VERSION", "2.1.0-mobile-web")
