import os
import re
from pathlib import Path
from urllib.parse import quote_plus

import pymysql


def require_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is required")
    return value


def identifier(value, label):
    if not re.fullmatch(r"[A-Za-z0-9_]+", value):
        raise RuntimeError(f"{label} contains unsupported characters")
    return value


def main():
    root_password = require_env("MYSQL_ROOT_PASSWORD")
    app_password = require_env("MYSQL_APP_PASSWORD")
    database = os.getenv("MYSQL_DATABASE", "veterinary_healthcare")
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    app_user = os.getenv("MYSQL_APP_USER", "vet_user")
    database = identifier(database, "MYSQL_DATABASE")
    app_user = identifier(app_user, "MYSQL_APP_USER")

    connection = pymysql.connect(
        host=host,
        port=port,
        user="root",
        password=root_password,
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4 "
                "COLLATE utf8mb4_unicode_ci"
            )
            cursor.execute(
                f"CREATE USER IF NOT EXISTS '{app_user}'@'localhost' "
                "IDENTIFIED BY %s",
                (app_password,),
            )
            cursor.execute(
                f"ALTER USER '{app_user}'@'localhost' IDENTIFIED BY %s",
                (app_password,),
            )
            cursor.execute(
                f"GRANT ALL PRIVILEGES ON `{database}`.* "
                f"TO '{app_user}'@'localhost'"
            )
            cursor.execute("FLUSH PRIVILEGES")
            cursor.execute(f"USE `{database}`")

            schema = (
                Path(__file__).resolve().parents[1]
                / "database"
                / "schema.sql"
            ).read_text(encoding="utf-8")
            schema = schema.replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ")
            statements = [
                statement.strip()
                for statement in schema.split(";")
                if statement.strip()
                and not statement.strip().upper().startswith(
                    ("CREATE DATABASE", "USE ")
                )
            ]
            for statement in statements:
                cursor.execute(statement)
    finally:
        connection.close()

    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        raise RuntimeError("backend/.env does not exist")
    lines = env_path.read_text(encoding="utf-8").splitlines()
    database_url = (
        f"mysql+pymysql://{app_user}:{quote_plus(app_password)}"
        f"@{host}:{port}/{database}"
    )
    updated = [
        line
        for line in lines
        if not line.startswith("DATABASE_URL=")
    ]
    updated.append(f"DATABASE_URL={database_url}")
    env_path.write_text("\n".join(updated) + "\n", encoding="utf-8")
    print("MySQL database, application account, schema, and .env configured")


if __name__ == "__main__":
    main()
