from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class NotificationType(str, enum.Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


class NotificationStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    BOUNCED = "bounced"


class NotificationTemplate(str, enum.Enum):
    LEAD_WELCOME = "lead_welcome"
    APPOINTMENT_CONFIRMATION = "appointment_confirmation"
    APPOINTMENT_REMINDER_24H = "appointment_reminder_24h"
    APPOINTMENT_REMINDER_1H = "appointment_reminder_1h"
    APPOINTMENT_CANCELLATION = "appointment_cancellation"
    LEAD_FOLLOW_UP = "lead_follow_up"
    GDPR_CONSENT = "gdpr_consent"


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    
    # Notification Details
    type = Column(Enum(NotificationType), nullable=False)
    template = Column(Enum(NotificationTemplate), nullable=False)
    status = Column(Enum(NotificationStatus), default=NotificationStatus.PENDING)
    
    # Recipient Information
    recipient_email = Column(String(255))
    recipient_phone = Column(String(20))
    recipient_name = Column(String(100))
    
    # Content
    subject = Column(String(200))
    body = Column(Text)
    body_html = Column(Text)
    
    # Template Data
    template_data = Column(JSON, default={})
    
    # Delivery Information
    sent_at = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    failed_at = Column(DateTime(timezone=True))
    failure_reason = Column(Text)
    
    # External Service IDs
    external_id = Column(String(255))  # Email/SMS service message ID
    delivery_receipt = Column(JSON, default={})
    
    # Related Entities
    lead_id = Column(Integer, ForeignKey("leads.id"))
    appointment_id = Column(Integer, ForeignKey("appointments.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Retry Logic
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    next_retry_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    lead = relationship("Lead", back_populates="notifications")
    appointment = relationship("Appointment", back_populates="notifications")
    user = relationship("User")
    
    def __repr__(self):
        return f"<Notification(id={self.id}, type='{self.type}', status='{self.status}')>"
    
    @property
    def is_successful(self) -> bool:
        return self.status in [NotificationStatus.SENT, NotificationStatus.DELIVERED]
    
    @property
    def can_retry(self) -> bool:
        from datetime import datetime, timezone
        return (
            self.status == NotificationStatus.FAILED and
            self.retry_count < self.max_retries and
            (self.next_retry_at is None or self.next_retry_at <= datetime.now(timezone.utc))
        )
    
    @property
    def recipient_contact(self) -> str:
        return self.recipient_email or self.recipient_phone or "Unknown"
