"""Admin task: create a database, a role and an application user for one project.

Uses the root account from milvus/.env and writes the application credentials
into the project's .env. Safe to run again.

Run from the repository root:
    rag-vn-history/.venv/bin/python milvus/setup_db.py
"""
import secrets
from pathlib import Path

import requests

URI = "https://milvus.sit.centralretail.com.vn"
DATABASE = "history_vn"  # Milvus allows only letters, numbers and underscores
ROLE = "history_vn_writer"
USER = "history_app"
# The web chat only searches, so its account cannot change data
READER_ROLE = "history_vn_reader"
READER_USER = "history_reader"
READER_PRIVILEGES = [("CollectionReadOnly", "*"), ("ShowCollections", "*")]
# (privilege, collection): nothing outside DATABASE
PRIVILEGES = [("CollectionReadWrite", "*"), ("CreateCollection", "*"), ("ShowCollections", "*")]

ADMIN_ENV = Path(__file__).parent / ".env"
APP_ENV = Path(__file__).parent.parent / "rag-vn-history" / ".env"


def read_env(path: Path) -> dict:
    return dict(line.split("=", 1) for line in path.read_text().splitlines() if "=" in line)


def main() -> None:
    admin = read_env(ADMIN_ENV)
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {admin['MILVUS_USER']}:{admin['MILVUS_PASSWORD']}"

    def call(path: str, **body):
        response = session.post(f"{URI}/v2/vectordb/{path}", json=body, timeout=30)
        response.raise_for_status()
        result = response.json()
        if result["code"] != 0:
            raise RuntimeError(f"{path}: {result['message']}")
        return result.get("data")

    if DATABASE not in call("databases/list"):
        call("databases/create", dbName=DATABASE)
    if ROLE not in call("roles/list"):
        call("roles/create", roleName=ROLE)
    for privilege, collection in PRIVILEGES:
        call("roles/grant_privilege_v2", roleName=ROLE, privilege=privilege,
             collectionName=collection, dbName=DATABASE)

    app = read_env(APP_ENV)
    if USER not in call("users/list"):
        password = f"Hv-{secrets.token_hex(10)}9"
        call("users/create", userName=USER, password=password)
        app.update(MILVUS_URI=URI, MILVUS_DB=DATABASE, MILVUS_USER=USER, MILVUS_PASSWORD=password)
        APP_ENV.write_text("".join(f"{key}={value}\n" for key, value in app.items()))
        print(f"User {USER} created, credentials written to {APP_ENV}")
    call("users/grant_role", userName=USER, roleName=ROLE)
    print(f"Database {DATABASE}: role {ROLE} granted to {USER}")

    if READER_ROLE not in call("roles/list"):
        call("roles/create", roleName=READER_ROLE)
    for privilege, collection in READER_PRIVILEGES:
        call("roles/grant_privilege_v2", roleName=READER_ROLE, privilege=privilege,
             collectionName=collection, dbName=DATABASE)
    if READER_USER not in call("users/list"):
        password = f"Hr-{secrets.token_hex(10)}9"
        call("users/create", userName=READER_USER, password=password)
        app = read_env(APP_ENV)
        app["MILVUS_READER_PASSWORD"] = password
        APP_ENV.write_text("".join(f"{key}={value}\n" for key, value in app.items()))
    call("users/grant_role", userName=READER_USER, roleName=READER_ROLE)
    print(f"Database {DATABASE}: role {READER_ROLE} granted to {READER_USER}")


if __name__ == "__main__":
    main()
