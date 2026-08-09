"""
Analytics router to provide stats for shortened URLs.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
import models, schemas, auth
from database import get_db
from routers.url_router import serialize_url

router = APIRouter(prefix="/api/urls", tags=["Analytics"])

@router.get("/{short_code}/stats", response_model=schemas.URLStats)
def get_url_stats(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_required_user)
):
    """
    Retrieve click analytics for a specific URL. 
    User must own the URL.
    """
    url = db.query(models.URL).filter(
        (models.URL.short_code == short_code) | (models.URL.custom_alias == short_code)
    ).first()
    
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
        
    if url.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view stats for this URL")
        
    clicks = db.query(models.Click).filter(models.Click.url_id == url.id).order_by(models.Click.clicked_at.desc()).all()
    
    clicks_by_date = {}
    for click in clicks:
        date_str = click.clicked_at.strftime("%Y-%m-%d")
        clicks_by_date[date_str] = clicks_by_date.get(date_str, 0) + 1
        
    total_clicks = len(clicks)
    
    serialized_url = serialize_url(url, request, total_clicks)
    
    return schemas.URLStats(
        url=serialized_url,
        clicks=clicks,
        clicks_by_date=clicks_by_date,
        total_clicks=total_clicks
    )
