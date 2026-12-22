"""
Database configuration and session management.
"""

import os
import threading
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from fastapi import HTTPException, status
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import NullPool

IS_VERCEL = bool(os.environ.get("VERCEL"))
RAW_DATABASE_URL = (os.environ.get("DATABASE_URL") or "").strip().strip('"').strip("'")

_db_info = {
    "backend": "none",
    "configured": bool(RAW_DATABASE_URL),
    "is_vercel": IS_VERCEL,
    "uses_pooler": False,
    "is_direct_supabase": False,
    "sslmode": None,
    "parse_error": False,
}

_tables_ready = False
_tables_lock = threading.Lock()


def _normalize_database_url(raw_url: str) -> str:
    """Normalize PostgreSQL URLs and ensure SSL is configured for Supabase."""
    url = raw_url
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)

    if not url.startswith(("postgresql://", "postgresql+")):
        return url

    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
        port = parts.port
    except ValueError:
        _db_info["parse_error"] = True
        return url

    query_params = dict(parse_qsl(parts.query, keep_blank_values=True))
    is_supabase = host.endswith(".supabase.co") or host.endswith(".supabase.com")
    uses_pooler = "pooler.supabase.com" in host or port == 6543
    is_direct_supabase = host.endswith(".supabase.co") and host.startswith("db.")

    if is_supabase and "sslmode" not in query_params:
        query_params["sslmode"] = "require"

    _db_info["uses_pooler"] = uses_pooler
    _db_info["is_direct_supabase"] = is_direct_supabase
    _db_info["sslmode"] = query_params.get("sslmode")

    new_query = urlencode(query_params)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, new_query, parts.fragment))


if RAW_DATABASE_URL:
    DATABASE_URL = _normalize_database_url(RAW_DATABASE_URL)
    if DATABASE_URL.startswith(("postgresql://", "postgresql+")):
        _db_info["backend"] = "postgresql"
        engine_kwargs = {
            "pool_pre_ping": True,
            "connect_args": {"connect_timeout": 10},
        }
        # Avoid persistent connection pools on serverless Vercel or PgBouncer transaction poolers
        if IS_VERCEL or _db_info["uses_pooler"]:
            engine_kwargs["poolclass"] = NullPool
        else:
            engine_kwargs["pool_size"] = 5
            engine_kwargs["max_overflow"] = 10
        engine = create_engine(DATABASE_URL, **engine_kwargs)
    elif DATABASE_URL.startswith("sqlite"):
        _db_info["backend"] = "sqlite"
        engine = create_engine(
            DATABASE_URL,
            connect_args={"check_same_thread": False},
        )
    else:
        _db_info["backend"] = "other"
        engine = create_engine(DATABASE_URL, pool_pre_ping=True)
elif IS_VERCEL:
    # Do not fall back to read-only ./url_shortener.db or ephemeral /tmp on Vercel
    _db_info["backend"] = "missing"
    engine = None
else:
    # Local SQLite for development
    _db_info["backend"] = "sqlite"
    engine = create_engine(
        "sqlite:///./url_shortener.db",
        connect_args={"check_same_thread": False},
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) if engine is not None else None

Base = declarative_base()


def get_database_info() -> dict:
    """Return non-sensitive database configuration metadata for health checks."""
    return dict(_db_info)


def diagnose_db_error(exc: Exception) -> str:
    """Map common database connection errors to safe, actionable hints without leaking secrets."""
    msg = str(exc).lower()
    if _db_info["parse_error"]:
        return "DATABASE_URL could not be parsed. URL-encode special characters (such as @, :, #, ?) in your password."
    if "tenant or user not found" in msg:
        return "Supabase pooler rejected the user. Use the pooler username format 'postgres.<project-ref>' from Supabase Connect settings."
    if "password authentication failed" in msg:
        return "Database authentication failed. Verify the password in DATABASE_URL and URL-encode special characters."
    if "network is unreachable" in msg or "cannot assign requested address" in msg:
        return "IPv6-only Supabase direct connection failed on Vercel. Switch DATABASE_URL to the Supabase Session/Transaction Pooler URI (pooler.supabase.com)."
    if "could not translate host name" in msg or "name or service not known" in msg:
        return "Database hostname could not be resolved. Check if your Supabase project is paused (free tier pauses after 7 days of inactivity) or switch to the Supabase Pooler URI."
    if "timeout expired" in msg or "timed out" in msg:
        return "Connection to the database timed out. Check if your Supabase project is paused or blocking connections."
    if "connection refused" in msg:
        return "Database refused the connection. Verify the host and port (use 6543 for transaction pooler or 5432 for session pooler)."
    if "too many connections" in msg or "max clients" in msg:
        return "Database connection limit reached. Switch DATABASE_URL to the Supabase Transaction Pooler (port 6543)."
    if "ssl" in msg:
        return "SSL connection failed. Ensure '?sslmode=require' is included in DATABASE_URL."
    if "does not exist" in msg and "relation" in msg:
        return "Database tables do not exist yet. Verify startup initialization succeeded or re-hit /api/health once the database is reachable."
    if _db_info["is_direct_supabase"] and _db_info["is_vercel"]:
        return "Vercel (IPv4) cannot reliably reach Supabase direct db.<ref>.supabase.co (IPv6). Switch DATABASE_URL to the Supabase Pooler URI."
    return "Database connection failed. Check Vercel Runtime Logs and confirm your Supabase project is active and DATABASE_URL is correct."


def ensure_tables() -> None:
    """Create database tables once per process after the database becomes reachable."""
    global _tables_ready
    if engine is None:
        raise RuntimeError("DATABASE_URL is not configured.")
    if _tables_ready:
        return
    with _tables_lock:
        if _tables_ready:
            return
        Base.metadata.create_all(bind=engine)
        _tables_ready = True


def get_db():
    """
    Dependency to get the database session.
    Yields a SQLAlchemy session and ensures it is closed after use.
    """
    if SessionLocal is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured. Set the DATABASE_URL environment variable in Vercel.",
        )
    ensure_tables()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
