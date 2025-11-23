from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.report_generator import ReportGeneratorService

router = APIRouter()


@router.get("/reports/parent/{student_id}")
def generate_parent_report(student_id: int, db: Session = Depends(get_db)):
    """
    Genereer ouder rapport: "Wat kan je kind? Wat is volgende stap?"
    """
    try:
        report = ReportGeneratorService.generate_parent_report(db, student_id)
        return report
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")


@router.get("/reports/teacher-transfer/{student_id}")
def generate_teacher_transfer_report(student_id: int, db: Session = Depends(get_db)):
    """
    Genereer leerkracht overdracht rapport: "Hier staat je kind bij overgang"
    """
    try:
        report = ReportGeneratorService.generate_teacher_transfer_report(db, student_id)
        return report
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")


@router.get("/reports/remedial-support/{student_id}")
def generate_remedial_support_report(student_id: int, db: Session = Depends(get_db)):
    """
    Genereer remedial support rapport: "Dyscalculie verdacht - alle data"
    """
    try:
        report = ReportGeneratorService.generate_remedial_support_report(db, student_id)
        return report
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")

