from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid
from app.database import get_db
from app.schemas.exercise import (
    Exercise, ExerciseCreate, ExerciseResult, ExerciseResultCreate,
    ExerciseSessionRequest, ExerciseAnswer
)
from app.models.exercise import Exercise as ExerciseModel, ExerciseResult as ExerciseResultModel, ExerciseTemplate
from app.models.student import Student
from app.models.learning_path import LearningPath
from app.services.exercise_generator import ExerciseGenerator
from app.services.diagnostic_engine import DiagnosticEngine
from app.models.exercise import DiagnosticState

router = APIRouter()


@router.post("/exercises/session", response_model=List[Exercise])
def create_exercise_session(request: ExerciseSessionRequest, db: Session = Depends(get_db)):
    """Generate a new exercise session for a student"""
    try:
        oefeningen = ExerciseGenerator.generate_session(
            db=db,
            leerling_id=request.leerling_id,
            oefening_type=request.oefening_type,
            aantal_oefeningen=request.aantal_oefeningen,
            sessie_lengte_minuten=request.sessie_lengte_minuten
        )
        return oefeningen
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/exercises/{exercise_id}/answer", response_model=ExerciseResult)
def submit_answer(
    exercise_id: int,
    answer: ExerciseAnswer,
    db: Session = Depends(get_db)
):
    """Submit an answer to an exercise and get diagnostic feedback"""
    # Get exercise
    oefening = db.query(ExerciseModel).filter(ExerciseModel.id == exercise_id).first()
    if not oefening:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    # Check if answer is correct
    is_correct = abs(answer.gegeven_antwoord - oefening.correct_antwoord) < 0.01
    
    # Get session context
    sessie_oefeningen = db.query(ExerciseModel).filter(
        ExerciseModel.sessie_id == oefening.sessie_id
    ).all()
    aantal_in_sessie = len(sessie_oefeningen)
    
    # Calculate scores
    # Speed score: normalized based on target time
    leerling = db.query(Student).filter(Student.id == oefening.leerling_id).first()
    template = db.query(ExerciseTemplate).filter(ExerciseTemplate.id == oefening.template_id).first()
    
    doeltijd = template.doeltijd_seconden if template else 5.0
    if leerling and leerling.persoonlijke_doeltijd_basis:
        doeltijd = leerling.persoonlijke_doeltijd_basis
    
    snelheid_score = 1.0 - min(1.0, answer.reactietijd_seconden / (doeltijd * 2))
    juistheid_score = 1.0 if is_correct else 0.0
    
    # Determine diagnostic state for this single answer
    # (Full diagnostic state is calculated from multiple results)
    diagnostische_status = None
    if is_correct and answer.reactietijd_seconden < doeltijd:
        diagnostische_status = DiagnosticState.GROEN
    elif is_correct:
        diagnostische_status = DiagnosticState.GEEL
    elif answer.reactietijd_seconden < 3.0:  # Very fast but wrong
        diagnostische_status = DiagnosticState.PAARS
    else:
        diagnostische_status = DiagnosticState.BLAUW
    
    # Create result
    resultaat = ExerciseResultModel(
        oefening_id=exercise_id,
        leerling_id=oefening.leerling_id,
        gegeven_antwoord=answer.gegeven_antwoord,
        is_correct=is_correct,
        reactietijd_seconden=answer.reactietijd_seconden,
        snelheid_score=snelheid_score,
        juistheid_score=juistheid_score,
        diagnostische_status=diagnostische_status,
        sessie_id=oefening.sessie_id,
        aantal_items_in_sessie=aantal_in_sessie
    )
    
    db.add(resultaat)
    db.commit()
    db.refresh(resultaat)
    
    # Update learning path after answer
    _update_learning_path(db, oefening.leerling_id, oefening.template_id)
    
    # Update challenge progress if student is in a class
    leerling = db.query(Student).filter(Student.id == oefening.leerling_id).first()
    if leerling and leerling.klas_id:
        from app.services.motivation_service import MotivationService
        MotivationService.update_challenge_progress(db, leerling.klas_id, 1)
    
    # Check for new diplomas
    from app.services.motivation_service import MotivationService
    nieuwe_diplomas = MotivationService.check_diploma_eligibility(db, oefening.leerling_id)
    if nieuwe_diplomas:
        for diploma_data in nieuwe_diplomas:
            MotivationService.award_diploma(
                db,
                oefening.leerling_id,
                diploma_data["type"],
                diploma_data["naam"],
                diploma_data["beschrijving"],
                diploma_data["criteria_voltooid"]
            )
    
    return resultaat


def _update_learning_path(db: Session, leerling_id: int, template_id: int):
    """Update learning path based on recent results"""
    # Get or create learning path
    leerpad = db.query(LearningPath).filter(
        LearningPath.leerling_id == leerling_id,
        LearningPath.oefening_template_id == template_id
    ).first()
    
    if not leerpad:
        # Create new learning path
        template = db.query(ExerciseTemplate).filter(ExerciseTemplate.id == template_id).first()
        if not template:
            return
        
        leerpad = LearningPath(
            leerling_id=leerling_id,
            oefening_template_id=template_id,
            huidige_status=DiagnosticState.ROOD,
            fase=template.fase
        )
        db.add(leerpad)
        db.commit()
    
    # Get recent results for this exercise type
    recente_resultaten = db.query(ExerciseResultModel).join(ExerciseModel).filter(
        ExerciseModel.leerling_id == leerling_id,
        ExerciseModel.template_id == template_id,
        ExerciseResultModel.aangemaakt_op >= datetime.now().replace(day=1)  # This month
    ).all()
    
    if not recente_resultaten:
        return
    
    # Calculate averages
    totaal = len(recente_resultaten)
    correct = sum(1 for r in recente_resultaten if r.is_correct)
    gemiddelde_juistheid = correct / totaal if totaal > 0 else 0.0
    gemiddelde_snelheid = sum(r.reactietijd_seconden for r in recente_resultaten) / totaal if totaal > 0 else 0.0
    
    # Update learning path
    leerpad.gemiddelde_snelheid = gemiddelde_snelheid
    leerpad.gemiddelde_juistheid = gemiddelde_juistheid
    leerpad.aantal_pogingen = totaal
    leerpad.aantal_correct = correct
    leerpad.laatste_oefening_op = datetime.now()
    
    # Calculate diagnostic state
    nieuwe_status = DiagnosticEngine.calculate_diagnostic_state(
        gemiddelde_snelheid,
        gemiddelde_juistheid,
        totaal
    )
    leerpad.huidige_status = nieuwe_status
    
    # Check if automated
    if nieuwe_status == DiagnosticState.GROEN and not leerpad.is_geautomatiseerd:
        leerpad.is_geautomatiseerd = True
        leerpad.automatiseerd_op = datetime.now()
    
    # Update retention tracking if automated
    if leerpad.is_geautomatiseerd:
        from app.services.retention_service import RetentionService
        RetentionService.update_retention_after_exercise(db, leerling_id, template_id)
    
    # Calculate personal target time
    leerling = db.query(Student).filter(Student.id == leerling_id).first()
    template = db.query(ExerciseTemplate).filter(ExerciseTemplate.id == template_id).first()
    if leerling and template:
        leerpad.persoonlijke_doeltijd = DiagnosticEngine.calculate_personal_target_time(
            leerling,
            template.doeltijd_seconden,
            recente_resultaten
        )
    
    db.commit()


@router.get("/exercises/{exercise_id}", response_model=Exercise)
def get_exercise(exercise_id: int, db: Session = Depends(get_db)):
    """Get a specific exercise"""
    oefening = db.query(ExerciseModel).filter(ExerciseModel.id == exercise_id).first()
    if not oefening:
        raise HTTPException(status_code=404, detail="Exercise not found")
    return oefening


@router.get("/exercises/student/{student_id}/results", response_model=List[ExerciseResult])
def get_student_results(
    student_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all exercise results for a student"""
    resultaten = db.query(ExerciseResultModel).filter(
        ExerciseResultModel.leerling_id == student_id
    ).offset(skip).limit(limit).order_by(ExerciseResultModel.aangemaakt_op.desc()).all()
    return resultaten

