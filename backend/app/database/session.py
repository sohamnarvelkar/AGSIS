"""
AGSIS - Database session management
"""
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from app.core.config import settings
from app.models.models import Base

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_db_url = settings.DATABASE_URL
if _db_url == "sqlite+aiosqlite:///./agsis.db":
    _db_url = f"sqlite+aiosqlite:///{(_BACKEND_DIR / 'agsis.db').as_posix()}"

engine_kwargs = {
    "echo": settings.DEBUG,
}

# SQLite-specific settings for async
if "sqlite" in _db_url:
    engine_kwargs["connect_args"] = {"check_same_thread": False, "timeout": 30}
    engine_kwargs["poolclass"] = StaticPool

engine = create_async_engine(_db_url, **engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Create all tables. Use Alembic for production migrations."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
