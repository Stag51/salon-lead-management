from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.models.lead import Lead, LeadStatus, LeadSource
from app.schemas.lead import (
    LeadCreate,
    LeadUpdate,
    LeadResponse,
    LeadListResponse,
    LeadScoringResponse
)
from app.services.lead_service import LeadService
from app.ml.lead_scorer import LeadScorer

router = APIRouter()

# Initialize lead scorer
lead_scorer = LeadScorer()


@router.post("/", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    lead_data: LeadCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new lead with AI scoring"""
    lead_service = LeadService(db)
    
    # Score the lead using AI
    scoring_result = lead_scorer.score_lead(lead_data.dict())
    
    # Create lead with scoring results
    lead = await lead_service.create_lead(
        lead_data=lead_data,
        ai_score=scoring_result['score'],
        ai_confidence=scoring_result['confidence'],
        ai_qualification_reason=scoring_result['reason'],
        is_ai_qualified=scoring_result['is_qualified']
    )
    
    return LeadResponse.from_orm(lead)


@router.get("/", response_model=LeadListResponse)
async def get_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[LeadStatus] = None,
    source: Optional[LeadSource] = None,
    is_qualified: Optional[bool] = None,
    assigned_user_id: Optional[int] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get leads with filtering and pagination"""
    lead_service = LeadService(db)
    
    leads, total = await lead_service.get_leads(
        skip=skip,
        limit=limit,
        status=status,
        source=source,
        is_qualified=is_qualified,
        assigned_user_id=assigned_user_id,
        search=search
    )
    
    return LeadListResponse(
        leads=[LeadResponse.from_orm(lead) for lead in leads],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific lead by ID"""
    lead_service = LeadService(db)
    lead = await lead_service.get_lead(lead_id)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return LeadResponse.from_orm(lead)


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: int,
    lead_data: LeadUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a lead"""
    lead_service = LeadService(db)
    lead = await lead_service.update_lead(lead_id, lead_data)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return LeadResponse.from_orm(lead)


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Soft delete a lead"""
    lead_service = LeadService(db)
    success = await lead_service.delete_lead(lead_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Lead not found")


@router.post("/{lead_id}/qualify", response_model=LeadResponse)
async def qualify_lead(
    lead_id: int,
    is_qualified: bool,
    notes: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Manually qualify or reject a lead"""
    lead_service = LeadService(db)
    lead = await lead_service.qualify_lead(
        lead_id=lead_id,
        is_qualified=is_qualified,
        notes=notes,
        qualified_by=current_user.id
    )
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return LeadResponse.from_orm(lead)


@router.post("/{lead_id}/assign", response_model=LeadResponse)
async def assign_lead(
    lead_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Assign a lead to a user"""
    lead_service = LeadService(db)
    lead = await lead_service.assign_lead(lead_id, user_id)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return LeadResponse.from_orm(lead)


@router.post("/{lead_id}/score", response_model=LeadScoringResponse)
async def rescore_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Re-score a lead using AI"""
    lead_service = LeadService(db)
    lead = await lead_service.get_lead(lead_id)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    # Convert lead to dict for scoring
    lead_data = {
        'first_name': lead.first_name,
        'last_name': lead.last_name,
        'email': lead.email,
        'phone': lead.phone,
        'company': lead.company,
        'job_title': lead.job_title,
        'service_requested': lead.service_requested,
        'description': lead.description,
        'budget': lead.budget,
        'urgency': lead.urgency,
        'source': lead.source.value,
        'created_at': lead.created_at.isoformat() if lead.created_at else None
    }
    
    # Score the lead
    scoring_result = lead_scorer.score_lead(lead_data)
    
    # Update lead with new scoring
    updated_lead = await lead_service.update_lead_scoring(
        lead_id=lead_id,
        ai_score=scoring_result['score'],
        ai_confidence=scoring_result['confidence'],
        ai_qualification_reason=scoring_result['reason'],
        is_ai_qualified=scoring_result['is_qualified']
    )
    
    return LeadScoringResponse(
        lead=LeadResponse.from_orm(updated_lead),
        scoring_result=scoring_result
    )


@router.get("/dashboard/summary")
async def get_leads_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get leads dashboard summary statistics"""
    lead_service = LeadService(db)
    
    # Get date ranges
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Get statistics
    total_leads = await lead_service.get_leads_count()
    new_leads_today = await lead_service.get_leads_count(
        created_after=today
    )
    new_leads_week = await lead_service.get_leads_count(
        created_after=week_ago
    )
    new_leads_month = await lead_service.get_leads_count(
        created_after=month_ago
    )
    
    qualified_leads = await lead_service.get_leads_count(
        is_qualified=True
    )
    converted_leads = await lead_service.get_leads_count(
        status=LeadStatus.CONVERTED
    )
    
    # Calculate conversion rate
    conversion_rate = (converted_leads / total_leads * 100) if total_leads > 0 else 0
    
    return {
        "total_leads": total_leads,
        "new_leads_today": new_leads_today,
        "new_leads_week": new_leads_week,
        "new_leads_month": new_leads_month,
        "qualified_leads": qualified_leads,
        "converted_leads": converted_leads,
        "conversion_rate": round(conversion_rate, 2),
        "qualified_rate": round((qualified_leads / total_leads * 100) if total_leads > 0 else 0, 2)
    }


@router.get("/dashboard/trends")
async def get_leads_trends(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get leads trends over time"""
    lead_service = LeadService(db)
    
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    trends = await lead_service.get_leads_trends(start_date, end_date)
    
    return {
        "period_days": days,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "trends": trends
    }
