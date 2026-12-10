import os
import sys
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

# Enable UTF-8 encoding on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from advisor import CropAdvisor
from train import train_crop_model, MODEL_PATH
from weather_service import get_weather_by_city, get_weather_by_coordinates

import mimetypes

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
INDEX_PATH = os.path.join(FRONTEND_DIR, "index.html")

# Ensure model exists before server starts
if not os.path.exists(MODEL_PATH):
    print("Model not found. Training model now...")
    train_crop_model()

advisor = CropAdvisor()

class CropRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Override to keep logs clean
        sys.stderr.write("%s - - [%s] %s\n" % (self.address_string(), self.log_date_time_string(), format % args))

    def do_GET(self):
        clean_path = self.path.split("?")[0].lstrip("/")

        # API endpoint for weather & location detection
        if clean_path == "api/weather":
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            city = params.get("city", [""])[0]
            lat = params.get("lat", [None])[0]
            lon = params.get("lon", [None])[0]

            if lat and lon:
                try:
                    res = get_weather_by_coordinates(float(lat), float(lon))
                except Exception:
                    res = get_weather_by_city("telangana")
            elif city:
                res = get_weather_by_city(city)
            else:
                res = get_weather_by_city("telangana")

            res_bytes = json.dumps(res).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(res_bytes)
            return

        if clean_path == "" or clean_path == "index.html":
            target_file = INDEX_PATH
        elif clean_path in ["chart.html", "chart"]:
            target_file = os.path.join(STATIC_DIR, "chart.html")
        else:
            # Check frontend directory first, then static directory
            cand_frontend = os.path.normpath(os.path.join(FRONTEND_DIR, clean_path))
            cand_static = os.path.normpath(os.path.join(STATIC_DIR, clean_path))
            
            # Prevent path traversal
            if cand_frontend.startswith(FRONTEND_DIR) and os.path.isfile(cand_frontend):
                target_file = cand_frontend
            elif cand_static.startswith(STATIC_DIR) and os.path.isfile(cand_static):
                target_file = cand_static
            else:
                target_file = None

        if target_file and os.path.exists(target_file):
            mime_type, _ = mimetypes.guess_type(target_file)
            if not mime_type:
                mime_type = "application/octet-stream"
            if mime_type.startswith("text/") or mime_type in ["application/javascript", "application/json"]:
                mime_type += "; charset=utf-8"

            self.send_response(200)
            self.send_header("Content-Type", mime_type)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            with open(target_file, "rb") as f:
                self.wfile.write(f.read())
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        if self.path == "/api/predict":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode("utf-8"))
                result = advisor.predict(data, top_k=3)
                if 'location' in data and data['location']:
                    result['location'] = data['location']
                
                response_json = json.dumps(result).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(response_json)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(response_json)
            except Exception as e:
                err_response = json.dumps({"error": str(e)}).encode("utf-8")
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(err_response)
        else:
            self.send_error(404, "Unknown API Endpoint")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

def run_server(port=8000):
    server_address = ("", port)
    httpd = HTTPServer(server_address, CropRequestHandler)
    print(f"🌾 AI Crop Suggestion Web Server running at: http://localhost:{port}")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run_server(port)
