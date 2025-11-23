from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.intervention import InterventionType, InterventionStatus


class InterventionBase(BaseModel):
    leerling_id: int
    leerkracht_id: Optional[int] = None
    interventie_type: InterventionType
    status: InterventionStatus = InterventionStatus.VOORGESTELD
    beschrijving: str
    reden: Optional[str] = None
    verwachte_resultaat: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    is_ai_voorgesteld: bool = False
    ai_vertrouwensscore: Optional[float] = None


class InterventionCreate(InterventionBase):
    pass


class InterventionUpdate(BaseModel):
    status: Optional[InterventionStatus] = None
    beschrijving: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    effectiviteit_score: Optional[float] = None


class Intervention(InterventionBase):
    id: int
    gestart_op: Optional[datetime] = None
    voltooid_op: Optional[datetime] = None
    effectiviteit_score: Optional[float] = None
    aangemaakt_op: datetime
    bijgewerkt_op: Optional[datetime] = None

    class Config:
        from_attributes = True

