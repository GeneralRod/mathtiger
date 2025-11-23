from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class IntegrationType(str, enum.Enum):
    """Types of integrations"""
    LMS = "lms"
    ADMIN_SYSTEM = "admin_system"
    REEKENMETHODE = "rekenmethode"
    COMMUNICATIE = "communicatie"


class LMSProvider(str, enum.Enum):
    """LMS providers"""
    MOODLE = "moodle"
    CANVAS = "canvas"
    SMARTSCHOOL = "smartschool"
    ITSLEARNING = "itslearning"


class Integration(Base):
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True, index=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=True)
    klas_id = Column(Integer, ForeignKey("classes.id"), nullable=True)
    
    # Integration details
    integration_type = Column(String, nullable=False)  # IntegrationType enum value
    provider = Column(String, nullable=True)  # e.g., "moodle", "pluspunt"
    naam = Column(String, nullable=False)
    
    # Configuration
    config = Column(JSON, nullable=True)  # API keys, endpoints, etc.
    is_actief = Column(Boolean, default=True)
    
    # LTI 1.3 specific (for LMS)
    lti_client_id = Column(String, nullable=True)
    lti_deployment_id = Column(String, nullable=True)
    lti_platform_url = Column(String, nullable=True)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    bijgewerkt_op = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    school = relationship("School")
    klas = relationship("Class")


class MethodMapping(Base):
    """Mapping tussen rekenmethode doelen en platform oefeningen"""
    __tablename__ = "method_mappings"

    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    
    # Method details
    methode_naam = Column(String, nullable=False)  # "Pluspunt", "Wereld in Getallen", etc.
    methode_doel_id = Column(String, nullable=False)  # ID in the method system
    methode_doel_naam = Column(String, nullable=True)
    
    # Platform mapping
    oefening_template_id = Column(Integer, ForeignKey("exercise_templates.id"), nullable=False)
    
    # Metadata
    groep = Column(Integer, nullable=True)  # Which grade level
    blok = Column(Integer, nullable=True)  # Which block in method
    les = Column(Integer, nullable=True)  # Which lesson
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    integration = relationship("Integration")
    oefening_template = relationship("ExerciseTemplate")


class SyncLog(Base):
    """Log voor synchronisaties met externe systemen"""
    __tablename__ = "sync_logs"

    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    
    # Sync details
    sync_type = Column(String, nullable=False)  # "students", "grades", "progress"
    status = Column(String, nullable=False)  # "success", "error", "partial"
    aantal_items = Column(Integer, nullable=True)
    aantal_success = Column(Integer, nullable=True)
    aantal_errors = Column(Integer, nullable=True)
    
    # Error details
    error_message = Column(Text, nullable=True)
    error_details = Column(JSON, nullable=True)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    integration = relationship("Integration")

