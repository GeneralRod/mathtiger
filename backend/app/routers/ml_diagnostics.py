from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services.ml_diagnostics import MLDiagnosticsService
from app.models.ml_prediction import MLPrediction

router = APIRouter()


@router.post("/ml-diagnostics/student/{student_id}/analyze")
def analyze_student(student_id: int, db: Session = Depends(get_db)):
    """
    Voer ML analyse uit op student data
    """
    try:
        predictions = MLDiagnosticsService.analyze_student(db, student_id)
        return {
            "leerling_id": student_id,
            "predictions": [
                {
                    "type": p["type"],
                    "confidence_score": p["confidence_score"],
                    "details": p.get("details"),
                    "aanbeveling": p.get("aanbeveling")
                }
                for p in predictions
            ],
            "aantal_predictions": len(predictions)
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing student: {str(e)}")


@router.get("/ml-diagnostics/student/{student_id}/predictions")
def get_predictions(
    student_id: int,
    unverified_only: bool = Query(False, description="Only return unverified predictions"),
    db: Session = Depends(get_db)
):
    """
    Haal ML predictions op voor student
    """
    try:
        predictions = MLDiagnosticsService.get_predictions_for_student(
            db, student_id, unverified_only
        )
        return {
            "leerling_id": student_id,
            "predictions": [
                {
                    "id": p.id,
                    "type": p.prediction_type,
                    "confidence_score": p.confidence_score,
                    "prediction_value": p.prediction_value,
                    "aanbevolen_interventie": p.aanbevolen_interventie,
                    "is_geverifieerd": p.is_geverifieerd,
                    "is_juist": p.is_juist,
                    "aangemaakt_op": p.aangemaakt_op.isoformat()
                }
                for p in predictions
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting predictions: {str(e)}")


@router.post("/ml-diagnostics/predictions/{prediction_id}/verify")
def verify_prediction(
    prediction_id: int,
    is_juist: bool,
    opmerking: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Verifieer een ML prediction (door leerkracht)
    """
    try:
        prediction = MLDiagnosticsService.verify_prediction(
            db, prediction_id, is_juist, opmerking
        )
        return {
            "message": "Prediction verified",
            "prediction_id": prediction.id,
            "is_juist": prediction.is_juist
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error verifying prediction: {str(e)}")

