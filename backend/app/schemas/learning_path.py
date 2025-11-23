from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from app.models.exercise import Phase, DiagnosticState


class LearningPathBase(BaseModel):
    leerling_id: int
    oefening_template_id: int
    huidige_status: DiagnosticState = DiagnosticState.ROOD
    fase: Phase
    gemiddelde_snelheid: Optional[float] = None
    gemiddelde_juistheid: Optional[float] = None
    aantal_pogingen: int = 0
    aantal_correct: int = 0
    persoonlijke_doeltijd: Optional[float] = None
    is_geautomatiseerd: bool = False
    automatiseerd_op: Optional[datetime] = None
    laatste_oefening_op: Optional[datetime] = None
    onderhouds_frequentie: int = 0
    vereisten_gecontroleerd: bool = False
    vereisten_voldaan: bool = False


class LearningPathCreate(LearningPathBase):
    pass


class LearningPath(LearningPathBase):
    id: int
    aangemaakt_op: datetime
    bijgewerkt_op: Optional[datetime] = None

    class Config:
        from_attributes = True


class NumberSenseBase(BaseModel):
    leerling_id: int
    getalbegrip_score: float
    getalbegrip_type: str
    assessment_vraag: Optional[str] = None
    assessment_resultaat: Optional[Dict[str, Any]] = None


class NumberSenseCreate(NumberSenseBase):
    pass


class NumberSense(NumberSenseBase):
    id: int
    aangemaakt_op: datetime

    class Config:
        from_attributes = True


class RekenmuurVisualization(BaseModel):
    """Data for the rekenmuur (math wall) visualization"""
    leerling_id: int
    blokken: List[Dict[str, Any]]  # List of blocks with status, color, etc.
    totaal_geautomatiseerd: int
    totaal_in_progress: int
    totaal_nog_niet_begonnen: int

