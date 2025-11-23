from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.motivation_service import MotivationService
from app.models.motivation import Diploma, TeacherMessage

router = APIRouter()


@router.get("/motivation/student/{student_id}/summary")
def get_student_summary(student_id: int, db: Session = Depends(get_db)):
    """
    Haal volledige motivatie samenvatting op voor een student
    Combineert alle drie motivatie lagen
    """
    try:
        summary = MotivationService.get_student_summary(db, student_id)
        return summary
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting summary: {str(e)}")


@router.get("/motivation/class/{class_id}/challenge")
def get_class_challenge(class_id: int, db: Session = Depends(get_db)):
    """
    Haal actieve klas challenge op
    """
    try:
        challenge = MotivationService.get_class_challenge(db, class_id)
        if not challenge:
            return {"message": "Geen actieve challenge"}
        return challenge
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting challenge: {str(e)}")


@router.get("/motivation/student/{student_id}/diplomas")
def get_student_diplomas(student_id: int, db: Session = Depends(get_db)):
    """Haal alle diploma's van een student op"""
    try:
        diplomas = MotivationService.get_student_diplomas(db, student_id)
        return {
            "leerling_id": student_id,
            "diplomas": [
                {
                    "id": d.id,
                    "type": d.diploma_type,
                    "behaald_op": d.behaald_op.isoformat(),
                    "beschrijving": d.beschrijving
                }
                for d in diplomas
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting diplomas: {str(e)}")


@router.get("/motivation/student/{student_id}/diplomas/check")
def check_diploma_eligibility(student_id: int, db: Session = Depends(get_db)):
    """
    Check welke diploma's een student kan behalen
    """
    try:
        eligible = MotivationService.check_diploma_eligibility(db, student_id)
        return {
            "leerling_id": student_id,
            "eligible_diplomas": eligible
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking eligibility: {str(e)}")


@router.post("/motivation/student/{student_id}/diplomas/award")
def award_diploma(
    student_id: int,
    diploma_type: str,
    db: Session = Depends(get_db)
):
    """
    Geef diploma aan student
    """
    try:
        diploma = MotivationService.award_diploma(db, student_id, diploma_type)
        return {
            "message": "Diploma toegekend",
            "diploma": {
                "id": diploma.id,
                "type": diploma.diploma_type,
                "behaald_op": diploma.behaald_op.isoformat()
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error awarding diploma: {str(e)}")


@router.get("/motivation/student/{student_id}/messages")
def get_student_messages(student_id: int, db: Session = Depends(get_db)):
    """Haal leerkracht berichten op voor student"""
    try:
        messages = MotivationService.get_student_messages(db, student_id)
        return {
            "leerling_id": student_id,
            "messages": [
                {
                    "id": m.id,
                    "bericht": m.bericht,
                    "type": m.type,
                    "is_gelezen": m.is_gelezen,
                    "aangemaakt_op": m.aangemaakt_op.isoformat()
                }
                for m in messages
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting messages: {str(e)}")


@router.post("/motivation/student/{student_id}/messages/{message_id}/read")
def mark_message_read(
    student_id: int,
    message_id: int,
    db: Session = Depends(get_db)
):
    """Markeer bericht als gelezen"""
    try:
        message = MotivationService.mark_message_read(db, student_id, message_id)
        return {
            "message": "Bericht gemarkeerd als gelezen",
            "message_id": message.id
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error marking message read: {str(e)}")
