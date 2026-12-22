"""
Main FastAPI application file.
Initializes the app, configures middleware, includes routers, 
and sets up the redirection route.
"""

import os
from fastapi import FastAPI, Depends, Request, HTTPException, status
from fastapi.responses import RedirectResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import InterfaceError, OperationalError
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import models
from database import engine, get_db, ensure_tables, get_database_info, diagnose_db_error
from routers import auth_router, url_router, analytics_router

# Create DB tables (safely handle connection failures at startup)
try:
    ensure_tables()
except Exception as e:
    print(f"Warning: Database initialization error on startup: {e}")

app = FastAPI(
    title="URL Shortener",
    description="A complete URL shortening service with analytics and custom aliases.",
    version="1.0.0"
)


@app.exception_handler(OperationalError)
@app.exception_handler(InterfaceError)
async def database_exception_handler(request: Request, exc: Exception):
    """Return a clear JSON error instead of an opaque 500 when the DB is unreachable."""
    print(f"Database error on {request.method} {request.url.path}: {type(exc).__name__}")
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "detail": f"Database unavailable: {diagnose_db_error(exc)} (check /api/health)"
        },
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static directory exists and mount using absolute path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(auth_router.router)
app.include_router(url_router.router)
app.include_router(analytics_router.router)


@app.get("/api/health")
def health_check():
    """Check application and database connectivity (and keep Supabase active) without exposing credentials."""
    info = get_database_info()
    if engine is None:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "error",
                "database": "not_configured",
                "config": info,
                "hint": "DATABASE_URL environment variable is not set on Vercel.",
            },
        )
    try:
        ensure_tables()
        with engine.connect() as conn:
            # Query a real table so Supabase registers user database activity and does not auto-pause
            conn.execute(text("SELECT id FROM urls LIMIT 1"))
        return {
            "status": "ok",
            "database": "connected",
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "config": info,
        }
    except Exception as exc:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "error",
                "database": "unavailable",
                "checked_at": datetime.now(timezone.utc).isoformat(),
                "config": info,
                "error_type": type(exc).__name__,
                "hint": diagnose_db_error(exc),
            },
        )


@app.get("/")
def get_index():
    """Serve the landing page."""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "URL Shortener API is running. (static/index.html not found)"}

@app.get("/dashboard")
@app.get("/dashboard.html")
def get_dashboard():
    """Serve the dashboard page."""
    dashboard_path = os.path.join(STATIC_DIR, "dashboard.html")
    if os.path.exists(dashboard_path):
        return FileResponse(dashboard_path)
    return {"message": "Dashboard. (static/dashboard.html not found)"}

@app.get("/{short_code}")
def redirect_to_original(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Handle URL redirection.
    Looks up the short code, logs the click, and redirects.
    Skips known static file paths.
    """
    # Skip common static files and known paths
    if (
        short_code.lower() in url_router.RESERVED_PATHS
        or short_code.endswith((".css", ".js", ".png", ".jpg", ".jpeg", ".svg", ".ico"))
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        
    url = db.query(models.URL).filter(
        (models.URL.short_code == short_code) | (models.URL.custom_alias == short_code)
    ).first()
    
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    if not url.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL is disabled")
        
    if url.expires_at:
        expires_at = (
            url.expires_at.astimezone(timezone.utc)
            if url.expires_at.tzinfo is not None
            else url.expires_at.replace(tzinfo=timezone.utc)
        )
        if expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_410_GONE, detail="URL has expired")
        
    # Log click
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    referrer = request.headers.get("referer")
    
    click = models.Click(
        url_id=url.id,
        ip_address=client_ip,
        user_agent=user_agent,
        referrer=referrer
    )
    db.add(click)
    db.commit()
    
    return RedirectResponse(url.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
