from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base
from app.models.exercise import Phase, DiagnosticState


class LearningPath(Base):
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, index=True)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    oefening_template_id = Column(Integer, ForeignKey("exercise_templates.id"), nullable=False)
    
    # Progress tracking
    huidige_status = Column(SQLEnum(DiagnosticState), nullable=False, default=DiagnosticState.ROOD)
    fase = Column(SQLEnum(Phase), nullable=False)
    
    # Mastery metrics
    gemiddelde_snelheid = Column(Float, nullable=True)  # Average response time
    gemiddelde_juistheid = Column(Float, nullable=True)  # Average accuracy
    aantal_pogingen = Column(Integer, default=0)
    aantal_correct = Column(Integer, default=0)
    
    # Personalization
    persoonlijke_doeltijd = Column(Float, nullable=True)  # Calculated personal target time
    
    # Mastery status
    is_geautomatiseerd = Column(Boolean, default=False)  # Has reached "groen" state
    automatiseerd_op = Column(DateTime(timezone=True), nullable=True)  # When mastery was achieved
    
    # Retention tracking
    laatste_oefening_op = Column(DateTime(timezone=True), nullable=True)
    onderhouds_frequentie = Column(Integer, default=0)  # How often maintenance exercises are needed
    
    # Prerequisite checking
    vereisten_gecontroleerd = Column(Boolean, default=False)
    vereisten_voldaan = Column(Boolean, default=False)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    bijgewerkt_op = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    leerling = relationship("Student", back_populates="leerpaden")
    oefening_template = relationship("ExerciseTemplate", back_populates="leerpaden")


class NumberSenseAssessmentType(str, enum.Enum):
    """Types of number sense assessments"""
    AANTAL_LIJN = "aantal_lijn"
    GETALBEELDEN = "getalbeelden"
    TIEN_RAAM = "10_raam"
    BLOKJES = "blokjes"
    SPLITSEN_VISUEEL = "splitsen_visueel"
    TIENTAL_OVERSCHRIJDING = "tiental_overschrijding"


class NumberSense(Base):
    __tablename__ = "number_sense"

    id = Column(Integer, primary_key=True, index=True)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    oefening_template_id = Column(Integer, ForeignKey("exercise_templates.id"), nullable=True)
    
    # Number sense assessment
    getalbegrip_score = Column(Float, nullable=False)  # 0.0 to 1.0
    getalbegrip_type = Column(String, nullable=False)  # "aantal_lijn", "getalbeelden", "10_raam", etc.
    assessment_type = Column(String, nullable=True)  # Enum value from NumberSenseAssessmentType
    
    # Assessment data
    assessment_vraag = Column(String, nullable=True)  # e.g., "Toon 3+4 met blokjes"
    assessment_resultaat = Column(JSON, nullable=True)  # Detailed assessment data
    correct_antwoord = Column(Float, nullable=True)  # Correct answer for the assessment
    gegeven_antwoord = Column(Float, nullable=True)  # Student's answer
    is_correct = Column(Boolean, nullable=True)  # Whether answer was correct
    
    # Context
    sessie_id = Column(String, nullable=True, index=True)  # Group assessments in session
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    leerling = relationship("Student", back_populates="getalbegrip_scores")

