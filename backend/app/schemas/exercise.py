from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.exercise import ExerciseType, Phase, DiagnosticState


class ExerciseTemplateBase(BaseModel):
    oefening_type: ExerciseType
    fase: Phase
    naam: str
    beschrijving: Optional[str] = None
    min_waarde: int
    max_waarde: int
    doeltijd_seconden: float = 5.0
    minimale_juistheid: float = 0.95
    vereiste_oefeningen: Optional[List[str]] = None
    ondersteuning_visueel: bool = True
    ondersteuning_auditief: bool = False
    volgorde: int
    actief: bool = True


class ExerciseTemplateCreate(ExerciseTemplateBase):
    pass


class ExerciseTemplate(ExerciseTemplateBase):
    id: int
    aangemaakt_op: datetime

    class Config:
        from_attributes = True


class ExerciseBase(BaseModel):
    template_id: int
    leerling_id: int
    vraag: str
    correct_antwoord: float
    alternatieve_antwoorden: Optional[List[float]] = None
    visuele_ondersteuning: Optional[Dict[str, Any]] = None
    sessie_id: Optional[str] = None
    volgorde_in_sessie: Optional[int] = None


class ExerciseCreate(ExerciseBase):
    pass


class Exercise(ExerciseBase):
    id: int
    aangemaakt_op: datetime

    class Config:
        from_attributes = True


class ExerciseResultBase(BaseModel):
    oefening_id: int
    leerling_id: int
    gegeven_antwoord: Optional[float] = None
    is_correct: bool
    reactietijd_seconden: float
    snelheid_score: Optional[float] = None
    juistheid_score: Optional[float] = None
    diagnostische_status: Optional[DiagnosticState] = None
    fout_type: Optional[str] = None
    fout_analyse: Optional[Dict[str, Any]] = None
    sessie_id: Optional[str] = None
    aantal_items_in_sessie: Optional[int] = None


class ExerciseResultCreate(ExerciseResultBase):
    pass


class ExerciseResult(ExerciseResultBase):
    id: int
    aangemaakt_op: datetime

    class Config:
        from_attributes = True


class ExerciseSessionRequest(BaseModel):
    """Request to generate a new exercise session"""
    leerling_id: int
    oefening_type: Optional[ExerciseType] = None  # If None, system chooses based on learning path
    aantal_oefeningen: int = 10
    sessie_lengte_minuten: Optional[int] = None  # If provided, overrides aantal_oefeningen


class ExerciseAnswer(BaseModel):
    """Student's answer to an exercise"""
    oefening_id: int
    gegeven_antwoord: float
    reactietijd_seconden: float

