from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class InterventionType(str, enum.Enum):
    """Types of interventions"""
    SESSIE_LENGTE_AANPASSEN = "sessie_lengte_aanpassen"
    SNEELHEID_TERUGNEMEN = "snelheid_terugnemen"
    MEER_OEFENTIJD = "meer_oefentijd"
    VISUELE_ONDERSTEUNING = "visuele_ondersteuning"
    FYSIEKE_MANIPULATIE = "fysieke_manipulatie"
    STRATEGIE_TRAINING = "strategie_training"
    GETALBEGRIP_VERSTERKEN = "getalbegrip_versterken"
    RETENTION_PROTOCOL = "retention_protocol"
    REMEDIAL_SUPPORT = "remedial_support"


class InterventionStatus(str, enum.Enum):
    """Status of intervention"""
    VOORGESTELD = "voorgesteld"
    GOEDGEKEURD = "goedgekeurd"
    ACTIEF = "actief"
    VOLTOOID = "voltooid"
    GEWEIGERD = "geweigerd"


class Intervention(Base):
    __tablename__ = "interventions"

    id = Column(Integer, primary_key=True, index=True)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    leerkracht_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    
    # Intervention details
    interventie_type = Column(SQLEnum(InterventionType), nullable=False)
    status = Column(SQLEnum(InterventionStatus), default=InterventionStatus.VOORGESTELD)
    
    # Description and rationale
    beschrijving = Column(String, nullable=False)
    reden = Column(String, nullable=True)  # Why this intervention is suggested
    verwachte_resultaat = Column(String, nullable=True)
    
    # Parameters
    parameters = Column(JSON, nullable=True)  # e.g., {"sessie_lengte_minuten": 5, "frequentie_per_week": 6}
    
    # Tracking
    gestart_op = Column(DateTime(timezone=True), nullable=True)
    voltooid_op = Column(DateTime(timezone=True), nullable=True)
    effectiviteit_score = Column(Float, nullable=True)  # 0.0 to 1.0, measured after completion
    
    # AI/ML generated
    is_ai_voorgesteld = Column(Boolean, default=False)
    ai_vertrouwensscore = Column(Float, nullable=True)  # ML confidence score
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    bijgewerkt_op = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    leerling = relationship("Student", back_populates="interventies")
    leerkracht = relationship("Teacher")

