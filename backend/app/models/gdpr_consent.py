from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class GDPRConsent(Base):
    __tablename__ = "gdpr_consents"

    id = Column(Integer, primary_key=True, index=True)
    
    # Consent Information
    consent_type = Column(String(100), nullable=False)  # data_processing, marketing, cookies, etc.
    consent_version = Column(String(20), nullable=False)  # version of privacy policy
    consent_given = Column(Boolean, default=False)
    consent_date = Column(DateTime(timezone=True))
    consent_ip_address = Column(String(45))  # IPv6 compatible
    
    # User Information
    user_id = Column(Integer, ForeignKey("users.id"))
    lead_id = Column(Integer, ForeignKey("leads.id"))
    
    # Consent Details
    consent_method = Column(String(50))  # checkbox, button, implicit
    consent_location = Column(String(200))  # URL where consent was given
    consent_text = Column(Text)  # Text shown to user
    
    # Withdrawal Information
    withdrawn_at = Column(DateTime(timezone=True))
    withdrawal_method = Column(String(50))
    withdrawal_reason = Column(Text)
    
    # Data Processing Details
    data_categories = Column(JSON, default=[])  # Categories of data being processed
    processing_purposes = Column(JSON, default=[])  # Purposes for processing
    retention_period = Column(Integer)  # Days data will be retained
    
    # Legal Basis
    legal_basis = Column(String(100))  # consent, legitimate_interest, contract, etc.
    legitimate_interest_details = Column(Text)
    
    # Third Party Sharing
    third_parties = Column(JSON, default=[])  # List of third parties data is shared with
    international_transfers = Column(Boolean, default=False)
    transfer_countries = Column(JSON, default=[])
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User")
    lead = relationship("Lead")
    
    def __repr__(self):
        return f"<GDPRConsent(id={self.id}, type='{self.consent_type}', given={self.consent_given})>"
    
    @property
    def is_active(self) -> bool:
        return self.consent_given and self.withdrawn_at is None
    
    @property
    def days_since_consent(self) -> int:
        from datetime import datetime, timezone
        if not self.consent_date:
            return 0
        return (datetime.now(timezone.utc) - self.consent_date).days
    
    @property
    def days_until_expiry(self) -> int:
        if not self.retention_period:
            return None
        days_since = self.days_since_consent
        return max(0, self.retention_period - days_since)
