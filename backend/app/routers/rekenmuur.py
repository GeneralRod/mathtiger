from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.rekenmuur_service import RekenmuurService

router = APIRouter()


@router.get("/rekenmuur/student/{student_id}")
def get_student_rekenmuur(student_id: int, db: Session = Depends(get_db)):
    """
    Haal volledige rekenmuur op voor een specifieke student
    
    Returns:
    - Alle blokken met status, fase, percentage
    - Totaal statistieken (geautomatiseerd, in progress, nog niet begonnen)
    - Fase progressie per fase
    """
    try:
        rekenmuur_data = RekenmuurService.get_rekenmuur_for_student(db, student_id)
        return rekenmuur_data
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating rekenmuur: {str(e)}")


@router.get("/rekenmuur/class/{class_id}")
def get_class_rekenmuur(class_id: int, db: Session = Depends(get_db)):
    """
    Haal rekenmuur overzicht op voor een hele klas
    
    Returns aggregate statistics per fase voor alle leerlingen in de klas
    """
    try:
        rekenmuur_data = RekenmuurService.get_rekenmuur_for_class(db, class_id)
        return rekenmuur_data
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating class rekenmuur: {str(e)}")
