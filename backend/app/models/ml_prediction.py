from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class MLPredictionType(str, enum.Enum):
    """Types of ML predictions"""
    DYSCALCULIE_VERDACHT = "dyscalculie_verdacht"
    WERKGEHEUGEN_OVERLOAD = "werkgeheugen_overload"
    STRATEGIE_FOUT = "strategie_fout"
    RETENTION_RISK = "retention_risk"
    GETALBEGRIP_GAP = "getalbegrip_gap"
    MOTORISCHE_VERTRAGING = "motorische_vertraging"


class MLPrediction(Base):
    __tablename__ = "ml_predictions"

    id = Column(Integer, primary_key=True, index=True)
    leerling_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    
    # Prediction details
    prediction_type = Column(String, nullable=False)  # MLPredictionType enum value
    confidence_score = Column(Float, nullable=False)  # 0.0 to 1.0
    prediction_value = Column(JSON, nullable=True)  # Detailed prediction data
    
    # Features used for prediction
    input_features = Column(JSON, nullable=True)  # Features that led to this prediction
    
    # Status
    is_geverifieerd = Column(Boolean, default=False)  # Has teacher verified this?
    is_juist = Column(Boolean, nullable=True)  # Was prediction correct? (after verification)
    verificatie_opmerking = Column(Text, nullable=True)
    
    # Recommendations
    aanbevolen_interventie = Column(Text, nullable=True)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
    geverifieerd_op = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    leerling = relationship("Student", back_populates="ml_predictions")


class MLModelVersion(Base):
    """Track ML model versions for audit trail"""
    __tablename__ = "ml_model_versions"

    id = Column(Integer, primary_key=True, index=True)
    model_type = Column(String, nullable=False)  # e.g., "dyscalculie_detector"
    version = Column(String, nullable=False)  # e.g., "1.0.0"
    training_date = Column(DateTime(timezone=True), nullable=True)
    accuracy = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)
    
    aangemaakt_op = Column(DateTime(timezone=True), server_default=func.now())
