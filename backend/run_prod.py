import os
from waitress import serve
from app import create_app
from app.config import ProductionConfig


def main():
    ProductionConfig.validate()
    app = create_app(ProductionConfig)
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    threads = int(os.getenv("THREADS", "4"))
    print(f"Serving Smart Veterinary Healthcare on http://{host}:{port}")
    serve(app, host=host, port=port, threads=threads, url_scheme="http")


if __name__ == "__main__":
    main()
