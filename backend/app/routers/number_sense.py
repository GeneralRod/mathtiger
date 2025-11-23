from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services.number_sense_service import NumberSenseService
from app.models.learning_path import NumberSenseAssessmentType

router = APIRouter()


@router.post("/number-sense/assess")
def create_assessment(
    leerling_id: int = Query(..., description="Student ID"),
    assessment_type: str = Query(..., description="Type of assessment"),
    oefening_template_id: Optional[int] = Query(None, description="Optional exercise template ID"),
    db: Session = Depends(get_db)
):
    """
    Create a new number sense assessment
    
    Assessment types:
    - aantal_lijn: Show number on number line
    - getalbeelden: Show number with number images
    - 10_raam: Show number in 10-frame
    - blokjes: Show number with blocks
    - splitsen_visueel: Visual splitting
    - tiental_overschrijding: Ten crossing visualization
    """
    try:
        # Validate assessment type
        valid_types = [e.value for e in NumberSenseAssessmentType]
        if assessment_type not in valid_types:
            raise ValueError(f"Invalid assessment type. Must be one of: {valid_types}")
        
        assessment = NumberSenseService.create_assessment(
            db=db,
            student_id=leerling_id,
            assessment_type=assessment_type,
            oefening_template_id=oefening_template_id
        )
        return assessment
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating assessment: {str(e)}")


@router.post("/number-sense/submit")
def submit_assessment(
    leerling_id: int = Query(..., description="Student ID"),
    gegeven_antwoord: float = Query(..., description="Student's answer"),
    oefening_template_id: Optional[int] = Query(None, description="Optional exercise template ID"),
    assessment_data: dict = None,
    db: Session = Depends(get_db)
):
    """
    Submit assessment answer
    
    Body should contain assessment_data with:
    - assessment_type
    - correct_antwoord
    - vraag
    - visualisatie
    """
    try:
        if not assessment_data:
            raise ValueError("assessment_data is required")
        
        result = NumberSenseService.submit_assessment(
            db=db,
            student_id=leerling_id,
            assessment_data=assessment_data,
            gegeven_antwoord=gegeven_antwoord,
            oefening_template_id=oefening_template_id
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting assessment: {str(e)}")


@router.get("/number-sense/student/{student_id}")
def get_student_scores(
    student_id: int,
    limit: int = Query(50, description="Number of recent scores to return"),
    db: Session = Depends(get_db)
):
    """Get recent number sense scores for a student"""
    try:
        scores = NumberSenseService.get_student_scores(db, student_id, limit)
        return {
            "leerling_id": student_id,
            "scores": [
                {
                    "id": s.id,
                    "assessment_type": s.assessment_type,
                    "getalbegrip_score": s.getalbegrip_score,
                    "is_correct": s.is_correct,
                    "correct_antwoord": s.correct_antwoord,
                    "gegeven_antwoord": s.gegeven_antwoord,
                    "aangemaakt_op": s.aangemaakt_op.isoformat()
                }
                for s in scores
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting scores: {str(e)}")


@router.get("/number-sense/student/{student_id}/average")
def get_average_score(
    student_id: int,
    days: int = Query(30, description="Number of days to look back"),
    db: Session = Depends(get_db)
):
    """Get average number sense score over last N days"""
    try:
        average = NumberSenseService.get_average_score(db, student_id, days)
        return average
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating average: {str(e)}")
