from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, DateTime, Text
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class DiplomaType(str, enum.Enum):
    """Types of diplomas"""
    TAFELS_TOT_10 = "tafels_tot_10"
    OPTELLEN_TOT_20 = "optellen_tot_20"
    AFTREKKEN_TOT_20 = "aftrekken_tot_20"
    ALLE_TAFELS = "alle_tafels"
    DEELTAFELS = "deeltafels"
    AUTOMATISERING_GROEP_3 = "automatisering_groep_3"
    AUTOMATISERING_GROEP_4 = "automatisering_groep_4"
    AUTOMATISERING_GROEP_5 = "automatisering_groep_5"


class Diploma(Base):
    __tablename__ = "diplomas"

    id = Column(Integer, primary_key=True, index=True)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    diploma_type = Column(String, nullable=False)  # DiplomaType enum value
    behaald_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Metadata
    beschrijving = Column(Text, nullable=True)
    criteria_met = Column(JSON, nullable=True)  # Which criteria were met
    
    # Relationships
    leerling = relationship("Student", back_populates="diplomas")


class TeacherMessage(Base):
    __tablename__ = "teacher_messages"

    id = Column(Integer, primary_key=True, index=True)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    leerkracht_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    
    # Message content
    bericht = Column(Text, nullable=False)
    type = Column(String, nullable=False, default="feedback")  # feedback, milestone, encouragement
    
    # Status
    is_gelezen = Column(Boolean, default=False)
    gelezen_op = Column(DateTime(timezone=True), nullable=True)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    leerling = relationship("Student", back_populates="leerkracht_berichten")
    leerkracht = relationship("Teacher")


class ClassChallenge(Base):
    __tablename__ = "class_challenges"

    id = Column(Integer, primary_key=True, index=True)
    klas_id = Column(Integer, ForeignKey("classes.id"), nullable=False)
    
    # Challenge details
    naam = Column(String, nullable=False)
    beschrijving = Column(Text, nullable=True)
    doel_aantal_oefeningen = Column(Integer, nullable=False)
    huidige_aantal_oefeningen = Column(Integer, default=0)
    
    # Progress tracking
    start_datum = Column(DateTime(timezone=True), server_default=func.now())
    eind_datum = Column(DateTime(timezone=True), nullable=True)
    is_voltooid = Column(Boolean, default=False)
    voltooid_op = Column(DateTime(timezone=True), nullable=True)
    
    # Rewards/theme
    thema = Column(String, nullable=True)  # e.g., "eiland veroveren", "schatkist vullen"
    beloning = Column(Text, nullable=True)  # Description of reward
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    klas = relationship("Class", back_populates="challenges")
