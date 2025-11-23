from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.database import get_db
from app.services.transfer_service import TransferService

router = APIRouter()


class BulkTransferRequest(BaseModel):
    student_ids: List[int]
    new_class_id: int
    transfer_reason: str = "groepsovergang"


@router.post("/transfer/student/{student_id}/to-class/{new_class_id}")
def transfer_student(
    student_id: int,
    new_class_id: int,
    transfer_reason: str = "groepsovergang",
    db: Session = Depends(get_db)
):
    """
    Transfer student naar nieuwe klas/groep
    Behoudt volledige leerpad historie
    """
    try:
        result = TransferService.transfer_student(db, student_id, new_class_id, transfer_reason)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error transferring student: {str(e)}")


@router.post("/transfer/bulk")
def bulk_transfer_students(
    request: BulkTransferRequest,
    db: Session = Depends(get_db)
):
    """
    Transfer meerdere leerlingen tegelijk
    """
    try:
        result = TransferService.bulk_transfer_students(
            db,
            request.student_ids,
            request.new_class_id,
            request.transfer_reason
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error bulk transferring: {str(e)}")


@router.get("/transfer/student/{student_id}/evaluation")
def generate_transfer_evaluation(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Genereer evaluatie rapport voor transfer
    """
    try:
        evaluation = TransferService.generate_transfer_evaluation(db, student_id)
        return evaluation
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating evaluation: {str(e)}")


@router.get("/transfer/student/{student_id}/export")
def export_student_data(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Export alle student data voor overdracht naar andere school/system
    """
    try:
        export_data = TransferService.export_student_data(db, student_id)
        return export_data
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting data: {str(e)}")

