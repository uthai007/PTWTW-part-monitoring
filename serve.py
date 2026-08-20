"""Production entry point for the shared PC (192.168.213.33).

Run with: python serve.py
Then browse from any PC on the LAN to: http://192.168.213.33:8080
"""

from waitress import serve

from app import create_app

app = create_app()

if __name__ == "__main__":
    print("Serving PTW Taiwan Parts Monitoring on http://0.0.0.0:8080")
    print("On the LAN, browse to: http://192.168.213.33:8080")
    serve(app, host="0.0.0.0", port=8080)
