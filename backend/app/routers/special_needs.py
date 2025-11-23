from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.dyscalculia_service import DyscalculiaService
from app.services.translation_service import TranslationService

router = APIRouter()


@router.get("/special-needs/dyscalculia/{student_id}/assess")
def assess_dyscalculia_risk(student_id: int, db: Session = Depends(get_db)):
    """Voer dyscalculie assessment uit"""
    try:
        assessment = DyscalculiaService.assess_dyscalculia_risk(db, student_id)
        return assessment
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error assessing dyscalculia: {str(e)}")


@router.get("/special-needs/dyscalculia/{student_id}/exercises")
def get_adapted_exercises(
    student_id: int,
    aantal_oefeningen: int = 5,
    db: Session = Depends(get_db)
):
    """Genereer aangepaste oefeningen voor dyscalculie"""
    try:
        exercises = DyscalculiaService.get_adapted_exercises(
            db, student_id, aantal_oefeningen
        )
        return {
            "leerling_id": student_id,
            "exercises": exercises
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting exercises: {str(e)}")


@router.post("/special-needs/dyscalculia/{student_id}/flag")
def update_dyscalculia_flag(
    student_id: int,
    heeft_dyscalculie: bool,
    db: Session = Depends(get_db)
):
    """Update dyscalculie flag voor student"""
    try:
        student = DyscalculiaService.update_student_dyscalculia_flag(
            db, student_id, heeft_dyscalculie
        )
        return {
            "message": "Dyscalculie flag updated",
            "leerling_id": student.id,
            "heeft_dyscalculie_verdacht": student.heeft_dyscalculie_verdacht
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating flag: {str(e)}")


@router.get("/special-needs/translation/{student_id}/preferences")
def get_language_preferences(student_id: int, db: Session = Depends(get_db)):
    """Get language preferences for student"""
    try:
        preferences = TranslationService.get_student_language_preferences(db, student_id)
        return preferences
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting preferences: {str(e)}")


@router.get("/special-needs/translation/{student_id}/exercise/{exercise_id}")
def get_exercise_with_translation(
    student_id: int,
    exercise_id: int,
    db: Session = Depends(get_db)
):
    """Get exercise with translated instructions"""
    try:
        exercise = TranslationService.get_exercise_with_translation(
            db, student_id, exercise_id
        )
        return exercise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting exercise: {str(e)}")


@router.get("/special-needs/translation/translations/{taal}")
def get_translations(taal: str):
    """Get translations for a language"""
    translations = TranslationService.get_translations(taal)
    return {
        "taal": taal,
        "translations": translations
    }

