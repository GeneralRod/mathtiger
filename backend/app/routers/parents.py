from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services.parent_service import ParentService
from pydantic import BaseModel

router = APIRouter()


class FeedbackRequest(BaseModel):
    feedback: str
    feedback_type: str = "algemeen"


@router.get("/parents/{parent_id}/dashboard")
def get_parent_dashboard(parent_id: int, db: Session = Depends(get_db)):
    """
    Haal ouder dashboard data op
    """
    try:
        dashboard = ParentService.get_parent_dashboard(db, parent_id)
        return dashboard
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting dashboard: {str(e)}")


@router.get("/parents/{parent_id}/child/{child_id}/progress")
def get_child_progress(
    parent_id: int,
    child_id: int,
    db: Session = Depends(get_db)
):
    """
    Haal gedetailleerde voortgang op voor een specifiek kind
    """
    try:
        progress = ParentService.get_child_progress(db, parent_id, child_id)
        return progress
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting progress: {str(e)}")


@router.get("/parents/{parent_id}/child/{child_id}/tips")
def get_tips_for_home(
    parent_id: int,
    child_id: int,
    db: Session = Depends(get_db)
):
    """
    Genereer tips voor thuis oefenen
    """
    try:
        tips = ParentService.get_tips_for_home(db, child_id)
        return {
            "leerling_id": child_id,
            "tips": tips
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting tips: {str(e)}")


@router.post("/parents/{parent_id}/child/{child_id}/feedback")
def submit_feedback(
    parent_id: int,
    child_id: int,
    feedback_request: FeedbackRequest,
    db: Session = Depends(get_db)
):
    """
    Ouder kan feedback geven
    """
    try:
        result = ParentService.submit_feedback(
            db,
            parent_id,
            child_id,
            feedback_request.feedback,
            feedback_request.feedback_type
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting feedback: {str(e)}")


@router.get("/parents/{parent_id}/notifications")
def get_notifications(
    parent_id: int,
    limit: int = Query(20, description="Number of notifications to return"),
    db: Session = Depends(get_db)
):
    """Haal notificaties op voor ouder"""
    try:
        notifications = ParentService.get_notifications(db, parent_id, limit)
        return {
            "ouder_id": parent_id,
            "notifications": [
                {
                    "id": n.id,
                    "type": n.type,
                    "titel": n.titel,
                    "bericht": n.bericht,
                    "is_gelezen": n.is_gelezen,
                    "aangemaakt_op": n.aangemaakt_op.isoformat(),
                    "metadata": n.metadata
                }
                for n in notifications
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting notifications: {str(e)}")


@router.post("/parents/{parent_id}/notifications/{notification_id}/read")
def mark_notification_read(
    parent_id: int,
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Markeer notificatie als gelezen"""
    try:
        notification = ParentService.mark_notification_read(db, parent_id, notification_id)
        return {
            "message": "Notificatie gemarkeerd als gelezen",
            "notification_id": notification.id
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error marking notification read: {str(e)}")

