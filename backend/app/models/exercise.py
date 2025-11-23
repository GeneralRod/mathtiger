from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class ExerciseType(str, enum.Enum):
    """Types of math exercises"""
    SPLITSEN_TOT_10 = "splitsen_tot_10"
    OPTELLEN_TOT_10 = "optellen_tot_10"
    AFTREKKEN_TOT_10 = "aftrekken_tot_10"
    OPTELLEN_TOT_20 = "optellen_tot_20"
    AFTREKKEN_TOT_20 = "aftrekken_tot_20"
    OPTELLEN_TOT_100 = "optellen_tot_100"
    AFTREKKEN_TOT_100 = "aftrekken_tot_100"
    TAFEL_2 = "tafel_2"
    TAFEL_3 = "tafel_3"
    TAFEL_4 = "tafel_4"
    TAFEL_5 = "tafel_5"
    TAFEL_6 = "tafel_6"
    TAFEL_7 = "tafel_7"
    TAFEL_8 = "tafel_8"
    TAFEL_9 = "tafel_9"
    TAFEL_10 = "tafel_10"
    DEELTAFEL_2 = "deeltafel_2"
    DEELTAFEL_3 = "deeltafel_3"
    DEELTAFEL_4 = "deeltafel_4"
    DEELTAFEL_5 = "deeltafel_5"
    DEELTAFEL_6 = "deeltafel_6"
    DEELTAFEL_7 = "deeltafel_7"
    DEELTAFEL_8 = "deeltafel_8"
    DEELTAFEL_9 = "deeltafel_9"
    DEELTAFEL_10 = "deeltafel_10"
    BREUKEN_VOORBEREIDING = "breuken_voorbereiding"
    KOMMAGETALLEN = "kommagetallen"
    PROCENTEN = "procenten"


class Phase(str, enum.Enum):
    """Learning phases based on Bareka rekenmuur"""
    FASE_1A = "fase_1a"  # Groep 3
    FASE_1B = "fase_1b"  # Groep 4
    FASE_2 = "fase_2"    # Groep 5
    FASE_3 = "fase_3"    # Groep 6-8


class DiagnosticState(str, enum.Enum):
    """2D Diagnostic states: X-axis = Speed, Y-axis = Accuracy"""
    GROEN = "groen"  # Snel (<5s) EN juist (95%+)
    GEEL = "geel"    # Juist (95%+) maar traag (>5s)
    BLAUW = "blauw"  # Snel maar onnauwkeurig (>10% fouten)
    ORANJE = "oranje"  # Traag EN onnauwkeurig
    PAARS = "paars"  # Te snel, veel fouten (werkgeheugen overbelast)
    ROOD = "rood"    # Voorkennis ontbreekt


class ExerciseTemplate(Base):
    __tablename__ = "exercise_templates"

    id = Column(Integer, primary_key=True, index=True)
    oefening_type = Column(SQLEnum(ExerciseType), nullable=False, index=True)
    fase = Column(SQLEnum(Phase), nullable=False)
    naam = Column(String, nullable=False)
    beschrijving = Column(String, nullable=True)
    
    # Difficulty parameters
    min_waarde = Column(Integer, nullable=False)
    max_waarde = Column(Integer, nullable=False)
    
    # Target metrics
    doeltijd_seconden = Column(Float, default=5.0)  # Default target time
    minimale_juistheid = Column(Float, default=0.95)  # 95% accuracy required
    
    # Prerequisites (which exercises must be mastered first)
    vereiste_oefeningen = Column(JSON, nullable=True)  # List of exercise_type IDs
    
    # Visual/instructional support
    ondersteuning_visueel = Column(Boolean, default=True)  # Visual aids available
    ondersteuning_auditief = Column(Boolean, default=False)  # Audio instructions
    
    volgorde = Column(Integer, nullable=False)  # Order in learning path
    actief = Column(Boolean, default=True, nullable=False)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    oefeningen = relationship("Exercise", back_populates="template")
    leerpaden = relationship("LearningPath", back_populates="oefening_template")


class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)
    template_id = Column(Integer, ForeignKey("exercise_templates.id"), nullable=False)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    
    # Exercise content
    vraag = Column(String, nullable=False)  # e.g., "3 + 4 = ?"
    correct_antwoord = Column(Float, nullable=False)
    alternatieve_antwoorden = Column(JSON, nullable=True)  # Distractor answers
    
    # Visual support
    visuele_ondersteuning = Column(JSON, nullable=True)  # Visual aids data
    
    # Session context
    sessie_id = Column(String, nullable=True, index=True)  # Group exercises in session
    volgorde_in_sessie = Column(Integer, nullable=True)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    template = relationship("ExerciseTemplate", back_populates="oefeningen")
    leerling = relationship("Student")
    resultaten = relationship("ExerciseResult", back_populates="oefening", cascade="all, delete-orphan")


class ExerciseResult(Base):
    __tablename__ = "exercise_results"

    id = Column(Integer, primary_key=True, index=True)
    oefening_id = Column(Integer, ForeignKey("exercises.id"), nullable=False)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    
    # Answer data
    gegeven_antwoord = Column(Float, nullable=True)  # Null if no answer given
    is_correct = Column(Boolean, nullable=False)
    reactietijd_seconden = Column(Float, nullable=False)  # Time to answer
    
    # 2D Diagnostic data
    snelheid_score = Column(Float, nullable=True)  # Normalized speed score
    juistheid_score = Column(Float, nullable=True)  # Accuracy score
    diagnostische_status = Column(SQLEnum(DiagnosticState), nullable=True)
    
    # Error analysis
    fout_type = Column(String, nullable=True)  # "werkgeheugen", "getalbegrip", "strategie", "careless", etc.
    fout_analyse = Column(JSON, nullable=True)  # Detailed error analysis
    
    # Context
    sessie_id = Column(String, nullable=True, index=True)
    aantal_items_in_sessie = Column(Integer, nullable=True)  # For workload analysis
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    oefening = relationship("Exercise", back_populates="resultaten")
    leerling = relationship("Student", back_populates="oefenresultaten")

