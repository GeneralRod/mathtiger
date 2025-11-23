from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, DateTime
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    naam = Column(String, nullable=False, index=True)
    groep = Column(Integer, nullable=False)  # Groep 3-8
    klas_id = Column(Integer, ForeignKey("classes.id"), nullable=True)
    actief = Column(Boolean, default=True, nullable=False)
    
    # Personalization settings
    persoonlijke_doeltijd_basis = Column(Float, default=5.0)  # Baseline target time in seconds
    leersnelheid_factor = Column(Float, default=1.0)  # Learning speed multiplier
    
    # Special needs flags
    heeft_werkgeheugen_issues = Column(Boolean, default=False)
    heeft_dyscalculie_verdacht = Column(Boolean, default=False)
    heeft_motorische_vertraging = Column(Boolean, default=False)
    heeft_taalbarriere = Column(Boolean, default=False)
    
    # Preferences
    voorkeur_taal = Column(String, default="nl")  # nl, en, etc.
    voorkeur_input_type = Column(String, default="touch")  # touch, keyboard, voice
    
    # Metadata
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    bijgewerkt_op = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    klas = relationship("Class", back_populates="leerlingen")
    oefenresultaten = relationship("ExerciseResult", back_populates="leerling", cascade="all, delete-orphan")
    leerpaden = relationship("LearningPath", back_populates="leerling", cascade="all, delete-orphan")
    getalbegrip_scores = relationship("NumberSense", back_populates="leerling", cascade="all, delete-orphan")
    interventies = relationship("Intervention", back_populates="leerling", cascade="all, delete-orphan")
    diplomas = relationship("Diploma", back_populates="leerling", cascade="all, delete-orphan")
    leerkracht_berichten = relationship("TeacherMessage", back_populates="leerling", cascade="all, delete-orphan")
    ouders = relationship("ParentStudent", back_populates="leerling", cascade="all, delete-orphan")
    ouder_notificaties = relationship("ParentNotification", back_populates="leerling", cascade="all, delete-orphan")
    ml_predictions = relationship("MLPrediction", back_populates="leerling", cascade="all, delete-orphan")


class Class(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    naam = Column(String, nullable=False, index=True)
    groep = Column(Integer, nullable=False)  # Groep 3-8
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=True)
    leerkracht_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    actief = Column(Boolean, default=True, nullable=False)
    
    # Method integration
    gebruikte_methode = Column(String, nullable=True)  # "Pluspunt", "Wereld in Getallen", "Bareka", etc.
    methode_groep = Column(Integer, nullable=True)  # Which level in the method
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    school = relationship("School", back_populates="klassen")
    leerkracht = relationship("Teacher", back_populates="klassen")
    challenges = relationship("ClassChallenge", back_populates="klas", cascade="all, delete-orphan")
    leerlingen = relationship("Student", back_populates="klas")
    integrations = relationship("Integration", back_populates="klas", cascade="all, delete-orphan")


class School(Base):
    __tablename__ = "schools"

    id = Column(Integer, primary_key=True, index=True)
    naam = Column(String, nullable=False, index=True)
    actief = Column(Boolean, default=True, nullable=False)
    
    # Integration settings
    lms_type = Column(String, nullable=True)  # "Moodle", "Canvas", "Smartschool", etc.
    lms_config = Column(JSON, nullable=True)  # Configuration for LMS integration
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    klassen = relationship("Class", back_populates="school")
    leerkrachten = relationship("Teacher", back_populates="school")
    integrations = relationship("Integration", back_populates="school", cascade="all, delete-orphan")


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    naam = Column(String, nullable=False, index=True)
    email = Column(String, nullable=True, unique=True, index=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=True)
    actief = Column(Boolean, default=True, nullable=False)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    school = relationship("School", back_populates="leerkrachten")
    klassen = relationship("Class", back_populates="leerkracht")

