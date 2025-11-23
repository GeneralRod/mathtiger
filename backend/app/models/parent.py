from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Parent(Base):
    __tablename__ = "parents"

    id = Column(Integer, primary_key=True, index=True)
    naam = Column(String, nullable=False)
    email = Column(String, nullable=True, unique=True, index=True)
    telefoon = Column(String, nullable=True)
    
    # Communication preferences
    voorkeur_communicatie = Column(String, nullable=True)  # "email", "whatsapp", "app"
    ontvangt_notificaties = Column(Boolean, default=True)
    
    # Relationships
    kinderen = relationship("ParentStudent", back_populates="ouder", cascade="all, delete-orphan")
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    bijgewerkt_op = Column(DateTime(timezone=True), onupdate=func.now())


class ParentStudent(Base):
    """Many-to-many relationship between parents and students"""
    __tablename__ = "parent_students"

    id = Column(Integer, primary_key=True, index=True)
    ouder_id = Column(Integer, ForeignKey("parents.id"), nullable=False)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    
    # Relationship type
    relatie_type = Column(String, nullable=False, default="ouder")  # "ouder", "verzorger", "grootouder"
    
    # Permissions
    kan_voortgang_zien = Column(Boolean, default=True)
    kan_berichten_ontvangen = Column(Boolean, default=True)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    ouder = relationship("Parent", back_populates="kinderen")
    leerling = relationship("Student", back_populates="ouders")


class ParentNotification(Base):
    __tablename__ = "parent_notifications"

    id = Column(Integer, primary_key=True, index=True)
    ouder_id = Column(Integer, ForeignKey("parents.id"), nullable=False)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    
    # Notification content
    type = Column(String, nullable=False)  # "milestone", "diploma", "progress_update", "intervention"
    titel = Column(String, nullable=False)
    bericht = Column(Text, nullable=False)
    
    # Status
    is_gelezen = Column(Boolean, default=False)
    gelezen_op = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    extra_data = Column(JSON, nullable=True)  # Additional data (e.g., diploma type, milestone details)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    ouder = relationship("Parent")
    leerling = relationship("Student")

