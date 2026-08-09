"""
URL router for creating, listing, updating, and deleting shortened URLs.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import models, schemas, auth
from database import get_db
from utils.shortcode import generate_unique_code
from utils.qr import generate_qr
from sqlalchemy import func
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/api/urls", tags=["URLs"])

def serialize_url(url: models.URL, request: Request, total_clicks: int = 0) -> schemas.URLResponse:
    """
    Helper function to serialize a URL model into a URLResponse schema.
    """
    base_url = str(request.base_url)
    code = url.custom_alias if url.custom_alias else url.short_code
    short_url = f"{base_url}{code}"
    
    return schemas.URLResponse(
        id=url.id,
        short_code=url.short_code,
        original_url=url.original_url,
        custom_alias=url.custom_alias,
        short_url=short_url,
        created_at=url.created_at,
        expires_at=url.expires_at,
        is_active=url.is_active,
        total_clicks=total_clicks
    )

@router.post("/shorten", response_model=schemas.URLResponse)
def shorten_url(
    url_data: schemas.URLCreate, 
    request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(auth.get_current_user)
):
    """
    Create a new shortened URL. 
    If custom_alias is provided, validates and uses it.
    If authenticated, associates the URL with the user.
    """
    if url_data.custom_alias:
        if not re.match(r"^[a-zA-Z0-9-]{3,30}$", url_data.custom_alias):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Custom alias must be 3-30 characters long and contain only alphanumeric characters and hyphens."
            )
        
        existing = db.query(models.URL).filter(
            (models.URL.custom_alias == url_data.custom_alias) | 
            (models.URL.short_code == url_data.custom_alias)
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Custom alias is already in use."
            )
        
        short_code = url_data.custom_alias
    else:
        short_code = generate_unique_code(db)
        
    now = datetime.now(timezone.utc)
    max_expiry = now + timedelta(days=90) # 3 months max

    expires_at = url_data.expires_at
    if expires_at:
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at < now:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Expiration date cannot be in the past."
            )
        if expires_at > max_expiry:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum link expiration cannot exceed 3 months (90 days)."
            )
    else:
        expires_at = now + timedelta(days=15)

    new_url = models.URL(
        short_code=short_code,
        original_url=str(url_data.original_url),
        custom_alias=url_data.custom_alias,
        user_id=current_user.id if current_user else None,
        expires_at=expires_at
    )
    
    db.add(new_url)
    db.commit()
    db.refresh(new_url)
    
    return serialize_url(new_url, request)

@router.get("/", response_model=List[schemas.URLResponse])
def list_urls(
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_required_user)
):
    """
    List all URLs belonging to the current user, including total clicks.
    """
    urls = db.query(models.URL).filter(models.URL.user_id == current_user.id).all()
    
    results = []
    for url in urls:
        total_clicks = db.query(func.count(models.Click.id)).filter(models.Click.url_id == url.id).scalar()
        results.append(serialize_url(url, request, total_clicks))
        
    return results

@router.delete("/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_url(
    short_code: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_required_user)
):
    """
    Delete a shortened URL. User must own the URL.
    """
    url = db.query(models.URL).filter(
        (models.URL.short_code == short_code) | (models.URL.custom_alias == short_code)
    ).first()
    
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    if url.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this URL")
        
    db.delete(url)
    db.commit()
    return None

@router.patch("/{short_code}", response_model=schemas.URLResponse)
def update_url(
    short_code: str,
    url_data: schemas.URLUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_required_user)
):
    """
    Update alias, expiration, or active status of a URL. User must own the URL.
    """
    url = db.query(models.URL).filter(
        (models.URL.short_code == short_code) | (models.URL.custom_alias == short_code)
    ).first()
    
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    if url.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this URL")
        
    if url_data.custom_alias is not None:
        if url_data.custom_alias != url.custom_alias:
            if not re.match(r"^[a-zA-Z0-9-]{3,30}$", url_data.custom_alias):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Custom alias must be 3-30 characters long and contain only alphanumeric characters and hyphens."
                )
            existing = db.query(models.URL).filter(
                (models.URL.custom_alias == url_data.custom_alias) | 
                (models.URL.short_code == url_data.custom_alias)
            ).first()
            
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Custom alias is already in use."
                )
            url.custom_alias = url_data.custom_alias
            
    if url_data.expires_at is not None:
        now = datetime.now(timezone.utc)
        max_expiry = now + timedelta(days=90)
        exp = url_data.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if exp < now:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Expiration date cannot be in the past."
            )
        if exp > max_expiry:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum link expiration cannot exceed 3 months (90 days)."
            )
        url.expires_at = url_data.expires_at
        
    if url_data.is_active is not None:
        url.is_active = url_data.is_active
        
    db.commit()
    db.refresh(url)
    
    total_clicks = db.query(func.count(models.Click.id)).filter(models.Click.url_id == url.id).scalar()
    return serialize_url(url, request, total_clicks)

@router.get("/{short_code}/qr")
def get_qr(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Return a QR code image for the short URL.
    """
    url = db.query(models.URL).filter(
        (models.URL.short_code == short_code) | (models.URL.custom_alias == short_code)
    ).first()
    
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    base_url = str(request.base_url)
    code = url.custom_alias if url.custom_alias else url.short_code
    short_url = f"{base_url}{code}"
    
    qr_stream = generate_qr(short_url)
    return StreamingResponse(qr_stream, media_type="image/png")
