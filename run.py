"""Dev entry point: `python run.py`. For real use on the shared PC, use serve.py instead."""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
