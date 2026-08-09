"""
Main FastAPI application file.
Initializes the app, configures middleware, includes routers, 
and sets up the redirection route.
"""

import os
from fastapi import FastAPI, Depends, Request, HTTPException, status
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import models
from database import engine, get_db
from routers import auth_router, url_router, analytics_router

# Create DB tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="URL Shortener",
    description="A complete URL shortening service with analytics and custom aliases.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static directory exists
os.makedirs("static", exist_ok=True)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth_router.router)
app.include_router(url_router.router)
app.include_router(analytics_router.router)

@app.get("/")
def get_index():
    """Serve the landing page."""
    index_path = os.path.join("static", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "URL Shortener API is running. (static/index.html not found)"}

@app.get("/dashboard")
def get_dashboard():
    """Serve the dashboard page."""
    dashboard_path = os.path.join("static", "dashboard.html")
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
    if short_code in ["favicon.ico", "robots.txt", "static", "api", "dashboard"]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        
    url = db.query(models.URL).filter(
        (models.URL.short_code == short_code) | (models.URL.custom_alias == short_code)
    ).first()
    
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    if not url.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL is disabled")
        
    if url.expires_at and url.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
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
