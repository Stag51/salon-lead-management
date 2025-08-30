from typing import Optional, List
from pydantic import BaseModel, EmailStr, validator
from datetime import datetime
from enum import Enum

from app.models.lead import LeadStatus, LeadSource


class LeadCreate(BaseModel):
    """Schema for creating a new lead"""
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    service_requested: str
    description: Optional[str] = None
    budget: Optional[float] = None
    urgency: Optional[str] = None
    source: LeadSource = LeadSource.WEBSITE
    
    # GDPR consent
    gdpr_consent_given: bool = False
    marketing_consent: bool = False
    data_processing_consent: bool = False
    
    # Contact preferences
    preferred_contact_method: Optional[str] = None
    
    @validator('phone')
    def validate_phone(cls, v):
        if v and not v.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '').isdigit():
            raise ValueError('Invalid phone number format')
        return v
    
    @validator('budget')
    def validate_budget(cls, v):
        if v is not None and v < 0:
            raise ValueError('Budget cannot be negative')
        return v
    
    @validator('urgency')
    def validate_urgency(cls, v):
        if v and v.lower() not in ['low', 'medium', 'high']:
            raise ValueError('Urgency must be low, medium, or high')
        return v.lower() if v else None


class LeadUpdate(BaseModel):
    """Schema for updating a lead"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None
    service_requested: Optional[str] = None
    description: Optional[str] = None
    budget: Optional[float] = None
    urgency: Optional[str] = None
    source: Optional[LeadSource] = None
    status: Optional[LeadStatus] = None
    assigned_user_id: Optional[int] = None
    
    # GDPR consent updates
    gdpr_consent_given: Optional[bool] = None
    marketing_consent: Optional[bool] = None
    data_processing_consent: Optional[bool] = None
    
    # Contact preferences
    preferred_contact_method: Optional[str] = None
    
    @validator('phone')
    def validate_phone(cls, v):
        if v and not v.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '').isdigit():
            raise ValueError('Invalid phone number format')
        return v
    
    @validator('budget')
    def validate_budget(cls, v):
        if v is not None and v < 0:
            raise ValueError('Budget cannot be negative')
        return v
    
    @validator('urgency')
    def validate_urgency(cls, v):
        if v and v.lower() not in ['low', 'medium', 'high']:
            raise ValueError('Urgency must be low, medium, or high')
        return v.lower() if v else None


class LeadResponse(BaseModel):
    """Schema for lead response"""
    id: int
    first_name: str
    last_name: str
    email: str
    phone: Optional[str]
    company: Optional[str]
    job_title: Optional[str]
    service_requested: str
    description: Optional[str]
    budget: Optional[float]
    urgency: Optional[str]
    source: LeadSource
    status: LeadStatus
    
    # AI scoring
    ai_score: float
    ai_confidence: float
    ai_qualification_reason: Optional[str]
    is_ai_qualified: bool
    
    # Manual qualification
    is_manually_qualified: bool
    qualification_notes: Optional[str]
    
    # Assignment
    assigned_user_id: Optional[int]
    
    # GDPR
    gdpr_consent_given: bool
    gdpr_consent_date: Optional[datetime]
    marketing_consent: bool
    data_processing_consent: bool
    
    # Communication
    last_contact_date: Optional[datetime]
    contact_attempts: int
    preferred_contact_method: Optional[str]
    
    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime]
    qualified_at: Optional[datetime]
    converted_at: Optional[datetime]
    
    # Computed properties
    full_name: str
    is_qualified: bool
    days_since_created: int
    
    class Config:
        orm_mode = True


class LeadListResponse(BaseModel):
    """Schema for paginated lead list response"""
    leads: List[LeadResponse]
    total: int
    skip: int
    limit: int
    
    class Config:
        orm_mode = True


class LeadScoringResponse(BaseModel):
    """Schema for lead scoring response"""
    lead: LeadResponse
    scoring_result: dict
    
    class Config:
        orm_mode = True


class LeadQualificationRequest(BaseModel):
    """Schema for lead qualification request"""
    is_qualified: bool
    notes: Optional[str] = None


class LeadAssignmentRequest(BaseModel):
    """Schema for lead assignment request"""
    user_id: int


class LeadSearchRequest(BaseModel):
    """Schema for lead search request"""
    query: str
    filters: Optional[dict] = None
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"
