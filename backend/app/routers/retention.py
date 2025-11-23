from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services.retention_service import RetentionService

router = APIRouter()


@router.get("/retention/student/{student_id}/maintenance-needed")
def get_maintenance_needed(student_id: int, db: Session = Depends(get_db)):
    """
    Haal lijst op van geautomatiseerde doelen die onderhoud nodig hebben
    """
    try:
        maintenance = RetentionService.get_maintenance_needed(db, student_id)
        return {
            "leerling_id": student_id,
            "onderhoud_nodig": maintenance,
            "aantal": len(maintenance)
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting maintenance needed: {str(e)}")


@router.get("/retention/student/{student_id}/maintenance-session")
def get_maintenance_session(
    student_id: int,
    aantal_oefeningen: int = Query(5, description="Number of exercises in session"),
    db: Session = Depends(get_db)
):
    """
    Genereer een onderhoudssessie met oefeningen
    """
    try:
        session = RetentionService.get_maintenance_session(db, student_id, aantal_oefeningen)
        return {
            "leerling_id": student_id,
            "oefeningen": session,
            "aantal": len(session)
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating maintenance session: {str(e)}")


@router.get("/retention/student/{student_id}/risk")
def get_retention_risk(student_id: int, db: Session = Depends(get_db)):
    """
    Bepaal retention risk: welke doelen lopen risico om vergeten te worden
    """
    try:
        risk = RetentionService.get_retention_risk(db, student_id)
        return risk
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating retention risk: {str(e)}")


@router.get("/retention/student/{student_id}/schedule")
def get_maintenance_schedule(student_id: int, db: Session = Depends(get_db)):
    """
    Genereer onderhoudsschema voor komende periode
    """
    try:
        schedule = RetentionService.get_maintenance_schedule(db, student_id)
        return schedule
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating schedule: {str(e)}")


@router.post("/retention/student/{student_id}/template/{template_id}/update")
def update_retention(
    student_id: int,
    template_id: int,
    db: Session = Depends(get_db)
):
    """
    Update retention tracking na onderhoudssessie
    """
    try:
        path = RetentionService.update_retention(db, student_id, template_id)
        return {
            "message": "Retention updated",
            "leerpad_id": path.id,
            "onderhouds_frequentie": path.onderhouds_frequentie,
            "laatste_oefening": path.laatste_oefening_op.isoformat() if path.laatste_oefening_op else None
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating retention: {str(e)}")
