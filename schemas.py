"""
Pydantic schemas for data validation and serialization.
"""

from pydantic import BaseModel, HttpUrl, ConfigDict
from datetime import datetime
from typing import Optional, List, Dict

class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class URLBase(BaseModel):
    original_url: HttpUrl
    custom_alias: Optional[str] = None
    expires_at: Optional[datetime] = None

class URLCreate(URLBase):
    pass

class URLUpdate(BaseModel):
    custom_alias: Optional[str] = None
    expires_at: Optional[datetime] = None
    is_active: Optional[bool] = None

class URLResponse(BaseModel):
    id: int
    short_code: str
    original_url: str
    custom_alias: Optional[str] = None
    short_url: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    is_active: bool
    total_clicks: int = 0
    
    model_config = ConfigDict(from_attributes=True)

class ClickResponse(BaseModel):
    id: int
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    country: Optional[str] = None
    clicked_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class URLStats(BaseModel):
    url: URLResponse
    clicks: List[ClickResponse]
    clicks_by_date: Dict[str, int]
    total_clicks: int
