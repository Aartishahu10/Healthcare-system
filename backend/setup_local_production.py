import secrets
from pathlib import Path


def main():
    env_path = Path(__file__).with_name(".env")
    if env_path.exists():
        print(".env already exists; leaving it unchanged")
        return
    env_path.write_text(
        "\n".join([
            "FLASK_ENV=production",
            f"SECRET_KEY={secrets.token_urlsafe(48)}",
            f"JWT_SECRET_KEY={secrets.token_urlsafe(48)}",
            "DATABASE_URL=sqlite:///veterinary_healthcare.db",
            "FRONTEND_URL=http://localhost:5000",
            "MAX_CONTENT_LENGTH=5242880",
            "HOST=0.0.0.0",
            "PORT=5000",
            "THREADS=4",
            "",
        ]),
        encoding="utf-8",
    )
    print("Created backend/.env with random secrets and SQLite storage")


if __name__ == "__main__":
    main()
