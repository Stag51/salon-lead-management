from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class LeadStatus(str, enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    APPOINTMENT_BOOKED = "appointment_booked"
    CONVERTED = "converted"
    REJECTED = "rejected"
    LOST = "lost"


class LeadSource(str, enum.Enum):
    WEBSITE = "website"
    PHONE = "phone"
    EMAIL = "email"
    SOCIAL_MEDIA = "social_media"
    REFERRAL = "referral"
    WALK_IN = "walk_in"
    OTHER = "other"


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    
    # Contact Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(20))
    
    # Lead Details
    company = Column(String(200))
    job_title = Column(String(100))
    service_requested = Column(String(200), nullable=False)
    description = Column(Text)
    budget = Column(Float)
    urgency = Column(String(50))  # low, medium, high
    
    # Lead Source and Status
    source = Column(Enum(LeadSource), default=LeadSource.WEBSITE)
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    
    # AI Scoring
    ai_score = Column(Float, default=0.0)
    ai_confidence = Column(Float, default=0.0)
    ai_qualification_reason = Column(Text)
    is_ai_qualified = Column(Boolean, default=False)
    
    # Manual Qualification
    is_manually_qualified = Column(Boolean, default=False)
    qualification_notes = Column(Text)
    
    # Assignment
    assigned_user_id = Column(Integer, ForeignKey("users.id"))
    
    # GDPR Compliance
    gdpr_consent_given = Column(Boolean, default=False)
    gdpr_consent_date = Column(DateTime(timezone=True))
    marketing_consent = Column(Boolean, default=False)
    data_processing_consent = Column(Boolean, default=False)
    
    # Communication History
    last_contact_date = Column(DateTime(timezone=True))
    contact_attempts = Column(Integer, default=0)
    preferred_contact_method = Column(String(50))  # email, phone, sms
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    qualified_at = Column(DateTime(timezone=True))
    converted_at = Column(DateTime(timezone=True))
    
    # Soft delete
    deleted_at = Column(DateTime(timezone=True))
    
    # Relationships
    assigned_user = relationship("User", back_populates="leads")
    appointments = relationship("Appointment", back_populates="lead")
    notifications = relationship("Notification", back_populates="lead")
    
    def __repr__(self):
        return f"<Lead(id={self.id}, name='{self.first_name} {self.last_name}', status='{self.status}')>"
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_qualified(self) -> bool:
        return self.is_ai_qualified or self.is_manually_qualified
    
    @property
    def days_since_created(self) -> int:
        from datetime import datetime
        return (datetime.utcnow() - self.created_at).days if self.created_at else 0
