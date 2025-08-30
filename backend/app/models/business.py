from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    
    # Business Information
    name = Column(String(200), nullable=False)
    legal_name = Column(String(200))
    business_type = Column(String(100))
    industry = Column(String(100))
    
    # Contact Information
    email = Column(String(255), nullable=False)
    phone = Column(String(20))
    website = Column(String(255))
    
    # Address
    street_address = Column(String(255))
    city = Column(String(100))
    state = Column(String(100))
    postal_code = Column(String(20))
    country = Column(String(100), default="Germany")
    
    # Business Settings
    timezone = Column(String(50), default="Europe/Berlin")
    currency = Column(String(3), default="EUR")
    language = Column(String(10), default="de")
    
    # Working Hours (JSON format)
    working_hours = Column(JSON, default={
        "monday": {"start": "09:00", "end": "17:00", "enabled": True},
        "tuesday": {"start": "09:00", "end": "17:00", "enabled": True},
        "wednesday": {"start": "09:00", "end": "17:00", "enabled": True},
        "thursday": {"start": "09:00", "end": "17:00", "enabled": True},
        "friday": {"start": "09:00", "end": "17:00", "enabled": True},
        "saturday": {"start": "09:00", "end": "14:00", "enabled": False},
        "sunday": {"start": "09:00", "end": "17:00", "enabled": False}
    })
    
    # Services Configuration
    services = Column(JSON, default=[])
    appointment_duration_default = Column(Integer, default=60)  # minutes
    max_appointments_per_day = Column(Integer, default=8)
    
    # Notification Settings
    email_notifications_enabled = Column(Boolean, default=True)
    sms_notifications_enabled = Column(Boolean, default=False)
    reminder_hours_before = Column(Integer, default=24)
    
    # GDPR Settings
    gdpr_enabled = Column(Boolean, default=True)
    data_retention_days = Column(Integer, default=2555)  # 7 years
    privacy_policy_url = Column(String(500))
    terms_of_service_url = Column(String(500))
    
    # Branding
    logo_url = Column(String(500))
    primary_color = Column(String(7), default="#3B82F6")
    secondary_color = Column(String(7), default="#1F2937")
    
    # Integration Settings
    smtp_settings = Column(JSON, default={})
    sms_settings = Column(JSON, default={})
    payment_settings = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Business(id={self.id}, name='{self.name}')>"
    
    @property
    def full_address(self) -> str:
        parts = [self.street_address, self.city, self.state, self.postal_code, self.country]
        return ", ".join(filter(None, parts))
    
    @property
    def is_open_today(self) -> bool:
        from datetime import datetime
        import locale
        
        # Set locale for German day names
        locale.setlocale(locale.LC_TIME, 'de_DE.UTF-8')
        today = datetime.now().strftime("%A").lower()
        
        if today == "montag":
            day_key = "monday"
        elif today == "dienstag":
            day_key = "tuesday"
        elif today == "mittwoch":
            day_key = "wednesday"
        elif today == "donnerstag":
            day_key = "thursday"
        elif today == "freitag":
            day_key = "friday"
        elif today == "samstag":
            day_key = "saturday"
        elif today == "sonntag":
            day_key = "sunday"
        else:
            return False
            
        return self.working_hours.get(day_key, {}).get("enabled", False)
