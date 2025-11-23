"""
Script om test data te seeden voor het Rekenautomatisering platform
"""
from app.database import SessionLocal, init_db
from app.models.student import Student, Class, School, Teacher
from app.models.exercise import ExerciseTemplate, ExerciseType, Phase
from app.models.learning_path import LearningPath
from app.models.exercise import DiagnosticState

def seed_test_data():
    """Seed de database met test data"""
    db = SessionLocal()
    
    try:
        # Initialize database
        init_db()
        
        # Check if data already exists
        existing_student = db.query(Student).first()
        if existing_student:
            print("Test data already exists. Skipping seed.")
            return
        
        print("Seeding test data...")
        
        # Create school
        school = School(
            naam="Test Basisschool",
            plaats="Amsterdam",
            actief=True
        )
        db.add(school)
        db.flush()
        
        # Create teacher
        teacher = Teacher(
            naam="Juf Jansen",
            email="juf.jansen@test.nl",
            school_id=school.id,
            actief=True
        )
        db.add(teacher)
        db.flush()
        
        # Create class
        klas = Class(
            naam="Groep 4A",
            groep=4,
            school_id=school.id,
            leerkracht_id=teacher.id,
            actief=True
        )
        db.add(klas)
        db.flush()
        
        # Create test student
        student = Student(
            naam="Test Leerling",
            groep=4,
            klas_id=klas.id,
            actief=True,
            persoonlijke_doeltijd_basis=5.0
        )
        db.add(student)
        db.flush()
        
        # Seed exercise templates if they don't exist
        existing_template = db.query(ExerciseTemplate).first()
        if not existing_template:
            print("Seeding exercise templates...")
            templates = [
                {
                    "oefening_type": ExerciseType.SPLITSEN_TOT_10,
                    "fase": Phase.FASE_1A,
                    "naam": "Splitsen tot 10",
                    "beschrijving": "Splitsen van getallen tot 10",
                    "min_waarde": 1,
                    "max_waarde": 10,
                    "doeltijd_seconden": 5.0,
                    "volgorde": 1,
                    "actief": True
                },
                {
                    "oefening_type": ExerciseType.OPTELLEN_TOT_10,
                    "fase": Phase.FASE_1A,
                    "naam": "Optellen tot 10",
                    "beschrijving": "Optellen van getallen tot 10",
                    "min_waarde": 1,
                    "max_waarde": 10,
                    "doeltijd_seconden": 5.0,
                    "volgorde": 2,
                    "actief": True
                },
                {
                    "oefening_type": ExerciseType.OPTELLEN_TOT_20,
                    "fase": Phase.FASE_1B,
                    "naam": "Optellen tot 20",
                    "beschrijving": "Optellen van getallen tot 20",
                    "min_waarde": 1,
                    "max_waarde": 20,
                    "doeltijd_seconden": 5.0,
                    "volgorde": 3,
                    "actief": True
                },
                {
                    "oefening_type": ExerciseType.TAFEL_2,
                    "fase": Phase.FASE_1B,
                    "naam": "Tafel van 2",
                    "beschrijving": "Vermenigvuldigen met 2",
                    "min_waarde": 1,
                    "max_waarde": 10,
                    "doeltijd_seconden": 4.0,
                    "volgorde": 4,
                    "actief": True
                },
                {
                    "oefening_type": ExerciseType.TAFEL_5,
                    "fase": Phase.FASE_1B,
                    "naam": "Tafel van 5",
                    "beschrijving": "Vermenigvuldigen met 5",
                    "min_waarde": 1,
                    "max_waarde": 10,
                    "doeltijd_seconden": 4.0,
                    "volgorde": 5,
                    "actief": True
                },
            ]
            
            for template_data in templates:
                template = ExerciseTemplate(**template_data)
                db.add(template)
            
            db.flush()
            print(f"Created {len(templates)} exercise templates")
        
        # Create initial learning path for student
        first_template = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.volgorde == 1
        ).first()
        
        if first_template:
            learning_path = LearningPath(
                leerling_id=student.id,
                oefening_template_id=first_template.id,
                fase=first_template.fase,
                huidige_status=DiagnosticState.ROOD,
                aantal_pogingen=0,
                aantal_correct=0,
                gemiddelde_snelheid=0.0,
                gemiddelde_juistheid=0.0,
                is_geautomatiseerd=False
            )
            db.add(learning_path)
        
        db.commit()
        print("✓ Test data seeded successfully!")
        print(f"  - School: {school.naam}")
        print(f"  - Teacher: {teacher.naam}")
        print(f"  - Class: {klas.naam}")
        print(f"  - Student: {student.naam} (ID: {student.id})")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding test data: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_test_data()

