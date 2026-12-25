"""F5 调试前启动项目自带的 PostgreSQL，并检查后端能否连接。"""

import asyncio
import subprocess
from pathlib import Path

from sqlalchemy import text

from app.database import engine


PG_DIR = Path(__file__).resolve().parent / ".local-postgresql"


def ensure_postgres():
    pg_ctl = PG_DIR / "bin" / "pg_ctl.exe"
    data = PG_DIR / "data"
    log = PG_DIR / "postgres.log"
    if not pg_ctl.is_file() or not (data / "PG_VERSION").is_file():
        raise SystemExit(f"找不到本地 PostgreSQL 程序或数据目录，请检查 {PG_DIR}")

    command = [str(pg_ctl), "-D", str(data)]
    status = subprocess.run([*command, "status"], stdout=subprocess.DEVNULL)
    if status.returncode == 0:
        print("PostgreSQL 已在运行。")
        return
    if status.returncode != 3:
        raise SystemExit(f"检查 PostgreSQL 状态失败，退出码 {status.returncode}")

    port = engine.url.port or 5432
    print(f"正在启动 PostgreSQL (127.0.0.1:{port})...", flush=True)
    result = subprocess.run([
        *command, "-l", str(log), "-o", f"-h 127.0.0.1 -p {port}", "-w", "start",
    ])
    if result.returncode != 0:
        raise SystemExit(f"PostgreSQL 启动失败，请检查端口 {port} 和日志 {log}")


async def check_connection():
    try:
        async with asyncio.timeout(10), engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise SystemExit(
            f"数据库连接失败 ({type(exc).__name__})，请检查 backend/.env 的 DATABASE_URL。"
        ) from None
    finally:
        await engine.dispose()
    print("数据库连接成功，可以启动 FastAPI。")


if __name__ == "__main__":
    if engine.url.host in {"127.0.0.1", "localhost"}:
        ensure_postgres()
    asyncio.run(check_connection())
