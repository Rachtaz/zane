from pathlib import Path
import secrets

backend = Path(__file__).resolve().parent
root = backend.parent
if (root / ".env").exists() or (backend / ".env").exists():
    raise SystemExit("An .env file already exists; keep it and check it manually.")
password = secrets.token_hex(16)
(root / ".env").write_text(f"POSTGRES_PASSWORD={password}\n", encoding="utf-8")
(backend / ".env").write_text(
    f"DATABASE_URL=postgresql+asyncpg://study_dev:{password}@127.0.0.1:5434/study_business\n"
    f"JWT_SECRET_KEY={secrets.token_urlsafe(48)}\n"
    "ACCESS_TOKEN_MINUTES=15\nREFRESH_TOKEN_DAYS=7\nUPLOAD_DIR=uploads\n",
    encoding="utf-8",
)
print("Created root .env and backend/.env without printing passwords.")