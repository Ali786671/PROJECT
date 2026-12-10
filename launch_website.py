"""
Launch script for the Bank Poisson Model Validation Website
Starts a lightweight local HTTP server and opens the browser.
"""

import http.server
import socketserver
import webbrowser
import os
import sys

PORT = 5500
DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank_poisson_validator")

if not os.path.exists(DIRECTORY):
    # If run from inside bank_poisson_validator
    DIRECTORY = os.path.dirname(os.path.abspath(__file__))

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

def main():
    os.chdir(DIRECTORY)
    print("=" * 70)
    print("  Validating the Poisson Model for Customer Arrivals at a Bank Branch")
    print("                Using the Chi-Square Goodness of Fit Test             ")
    print("=" * 70)
    print(f"\n[+] Serving website from: {DIRECTORY}")
    print(f"[+] Opening URL: http://localhost:{PORT}")
    print("[+] Press Ctrl+C in this terminal window to stop the server.\n")

    # Try opening browser
    try:
        webbrowser.open(f"http://localhost:{PORT}")
    except Exception as e:
        print(f"Could not automatically open browser: {e}")

    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[+] Server stopped.")
    except Exception as e:
        print(f"\n[-] Error on port {PORT}: {e}")
        print(f"    You can also simply double-click 'bank_poisson_validator/index.html' to open it directly!")

if __name__ == "__main__":
    main()
