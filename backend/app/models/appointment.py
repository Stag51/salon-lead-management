from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, ForeignKey, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class AppointmentStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class AppointmentType(str, enum.Enum):
    CONSULTATION = "consultation"
    SERVICE = "service"
    FOLLOW_UP = "follow_up"
    ASSESSMENT = "assessment"
    OTHER = "other"


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    
    # Appointment Details
    title = Column(String(200), nullable=False)
    description = Column(Text)
    appointment_type = Column(Enum(AppointmentType), default=AppointmentType.CONSULTATION)
    status = Column(Enum(AppointmentStatus), default=AppointmentStatus.SCHEDULED)
    
    # Scheduling
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    duration_minutes = Column(Integer, default=60)
    
    # Location
    location = Column(String(200))
    room_number = Column(String(50))
    is_virtual = Column(Boolean, default=False)
    meeting_link = Column(String(500))
    
    # Participants
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    staff_member_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Pricing
    price = Column(Float)
    currency = Column(String(3), default="EUR")
    is_paid = Column(Boolean, default=False)
    payment_method = Column(String(50))
    
    # Reminders and Notifications
    reminder_sent_24h = Column(Boolean, default=False)
    reminder_sent_1h = Column(Boolean, default=False)
    confirmation_sent = Column(Boolean, default=False)
    
    # Notes and History
    notes = Column(Text)
    cancellation_reason = Column(Text)
    reschedule_reason = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    confirmed_at = Column(DateTime(timezone=True))
    cancelled_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Soft delete
    deleted_at = Column(DateTime(timezone=True))
    
    # Relationships
    lead = relationship("Lead", back_populates="appointments")
    staff_member = relationship("User", back_populates="appointments")
    notifications = relationship("Notification", back_populates="appointment")
    
    def __repr__(self):
        return f"<Appointment(id={self.id}, title='{self.title}', start_time='{self.start_time}')>"
    
    @property
    def is_upcoming(self) -> bool:
        from datetime import datetime, timezone
        return self.start_time > datetime.now(timezone.utc) and self.status in [
            AppointmentStatus.SCHEDULED, 
            AppointmentStatus.CONFIRMED
        ]
    
    @property
    def is_overdue(self) -> bool:
        from datetime import datetime, timezone
        return self.start_time < datetime.now(timezone.utc) and self.status == AppointmentStatus.SCHEDULED
    
    @property
    def formatted_duration(self) -> str:
        hours = self.duration_minutes // 60
        minutes = self.duration_minutes % 60
        if hours > 0:
            return f"{hours}h {minutes}m" if minutes > 0 else f"{hours}h"
        return f"{minutes}m"
