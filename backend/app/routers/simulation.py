"""
API endpoints voor simulatie van klas data
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.student import Class
from app.models.exercise import ExerciseTemplate
import subprocess
import sys
import os

router = APIRouter()


@router.post("/simulation/class/{class_id}/generate")
def generate_class_simulation(class_id: int, db: Session = Depends(get_db)):
    """
    Genereer simulatie data voor een klas
    Dit roept het simulate_class_data.py script aan
    """
    klas = db.query(Class).filter(Class.id == class_id).first()
    if not klas:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Check if templates exist
    templates = db.query(ExerciseTemplate).filter(ExerciseTemplate.actief == True).count()
    if templates == 0:
        raise HTTPException(
            status_code=400,
            detail="No exercise templates found. Please run migrate_seed_exercises.py first."
        )
    
    try:
        # Run simulation script
        script_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "simulate_class_data.py")
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(script_path)
        )
        
        if result.returncode != 0:
            raise HTTPException(
                status_code=500,
                detail=f"Simulation failed: {result.stderr}"
            )
        
        return {
            "message": "Simulation completed successfully",
            "class_id": class_id,
            "output": result.stdout
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error running simulation: {str(e)}"
        )


@router.post("/simulation/quick/{num_students}")
def quick_simulation(num_students: int = 10, db: Session = Depends(get_db)):
    """
    Snelle simulatie: maak een klas met studenten en basis resultaten
    """
    from app.models.student import School, Teacher, Student
    from app.models.exercise import ExerciseTemplate
    from app.models.learning_path import LearningPath
    from app.models.exercise import Exercise, ExerciseResult, DiagnosticState
    from datetime import datetime, timedelta
    import random
    
    # Get or create school/teacher/class
    school = db.query(School).first()
    if not school:
        school = School(naam="Test School", plaats="Amsterdam", actief=True)
        db.add(school)
        db.flush()
    
    teacher = db.query(Teacher).first()
    if not teacher:
        teacher = Teacher(naam="Test Teacher", email="test@test.nl", school_id=school.id, actief=True)
        db.add(teacher)
        db.flush()
    
    klas = db.query(Class).filter(Class.groep == 4).first()
    if not klas:
        klas = Class(naam="Groep 4A", groep=4, school_id=school.id, leerkracht_id=teacher.id, actief=True)
        db.add(klas)
        db.flush()
    
    # Get templates
    templates = db.query(ExerciseTemplate).filter(ExerciseTemplate.actief == True).limit(5).all()
    if not templates:
        raise HTTPException(status_code=400, detail="No exercise templates found")
    
    # Create students
    students = []
    for i in range(num_students):
        student = Student(
            naam=f"Leerling {i+1}",
            groep=4,
            klas_id=klas.id,
            actief=True
        )
        db.add(student)
        db.flush()
        students.append(student)
        
        # Generate results for each template
        for template in templates:
            # Create learning path
            lp = LearningPath(
                leerling_id=student.id,
                oefening_template_id=template.id,
                fase=template.fase,
                huidige_status=DiagnosticState.ROOD,
                aantal_pogingen=0,
                aantal_correct=0
            )
            db.add(lp)
            db.flush()
            
            # Generate 10 exercises
            num_correct = random.randint(3, 9)
            for j in range(10):
                exercise = Exercise(
                    leerling_id=student.id,
                    template_id=template.id,
                    sessie_id=f"quick_sim_{student.id}",
                    vraag=f"{template.naam} {j+1}",
                    correct_antwoord=random.randint(1, 20)
                )
                db.add(exercise)
                db.flush()
                
                is_correct = j < num_correct
                result = ExerciseResult(
                    oefening_id=exercise.id,
                    leerling_id=student.id,
                    gegeven_antwoord=exercise.correct_antwoord if is_correct else exercise.correct_antwoord + random.randint(-2, 2),
                    is_correct=is_correct,
                    reactietijd_seconden=random.uniform(3.0, 8.0),
                    snelheid_score=random.uniform(0.3, 0.9),
                    juistheid_score=1.0 if is_correct else 0.0,
                    diagnostische_status=DiagnosticState.GEEL if is_correct else DiagnosticState.BLAUW
                )
                db.add(result)
            
            # Update learning path
            lp.aantal_pogingen = 10
            lp.aantal_correct = num_correct
            lp.gemiddelde_juistheid = num_correct / 10.0
            lp.gemiddelde_snelheid = random.uniform(4.0, 7.0)
            lp.laatste_oefening_op = datetime.now() - timedelta(days=random.randint(0, 7))
            
            if num_correct >= 9:
                lp.huidige_status = DiagnosticState.GROEN
                lp.is_geautomatiseerd = True
            elif num_correct >= 7:
                lp.huidige_status = DiagnosticState.GEEL
            else:
                lp.huidige_status = DiagnosticState.BLAUW
    
    db.commit()
    
    return {
        "message": f"Quick simulation completed",
        "students_created": len(students),
        "class_id": klas.id,
        "templates_used": len(templates)
    }

