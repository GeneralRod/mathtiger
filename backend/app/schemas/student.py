from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from app.models.exercise import ExerciseType, Phase, DiagnosticState
from app.models.intervention import InterventionType, InterventionStatus


class StudentBase(BaseModel):
    naam: str
    groep: int
    klas_id: Optional[int] = None
    actief: bool = True
    persoonlijke_doeltijd_basis: float = 5.0
    leersnelheid_factor: float = 1.0
    heeft_werkgeheugen_issues: bool = False
    heeft_dyscalculie_verdacht: bool = False
    heeft_motorische_vertraging: bool = False
    heeft_taalbarriere: bool = False
    voorkeur_taal: str = "nl"
    voorkeur_input_type: str = "touch"


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    naam: Optional[str] = None
    groep: Optional[int] = None
    klas_id: Optional[int] = None
    actief: Optional[bool] = None
    persoonlijke_doeltijd_basis: Optional[float] = None
    leersnelheid_factor: Optional[float] = None
    heeft_werkgeheugen_issues: Optional[bool] = None
    heeft_dyscalculie_verdacht: Optional[bool] = None
    heeft_motorische_vertraging: Optional[bool] = None
    heeft_taalbarriere: Optional[bool] = None
    voorkeur_taal: Optional[str] = None
    voorkeur_input_type: Optional[str] = None


class Student(StudentBase):
    id: int
    aangemaakt_op: datetime
    bijgewerkt_op: Optional[datetime] = None

    class Config:
        from_attributes = True


class ClassBase(BaseModel):
    naam: str
    groep: int
    school_id: Optional[int] = None
    leerkracht_id: Optional[int] = None
    actief: bool = True
    gebruikte_methode: Optional[str] = None
    methode_groep: Optional[int] = None


class ClassCreate(ClassBase):
    pass


class Class(ClassBase):
    id: int
    aangemaakt_op: datetime

    class Config:
        from_attributes = True


class SchoolBase(BaseModel):
    naam: str
    actief: bool = True
    lms_type: Optional[str] = None
    lms_config: Optional[dict] = None


class SchoolCreate(SchoolBase):
    pass


class School(SchoolBase):
    id: int
    aangemaakt_op: datetime

    class Config:
        from_attributes = True


class TeacherBase(BaseModel):
    naam: str
    email: Optional[EmailStr] = None
    school_id: Optional[int] = None
    actief: bool = True


class TeacherCreate(TeacherBase):
    pass


class Teacher(TeacherBase):
    id: int
    aangemaakt_op: datetime

    class Config:
        from_attributes = True

