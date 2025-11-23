"""
Test setup script - Maakt test data aan voor development
"""
from app.database import SessionLocal, init_db
from app.models.student import Student, Class, School, Teacher
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseTemplate

def setup_test_data():
    """Maak test data aan: school, teacher, class, student"""
    init_db()
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_student = db.query(Student).filter(Student.id == 1).first()
        if existing_student:
            print("✅ Test data bestaat al!")
            print(f"   Student ID: {existing_student.id} - {existing_student.naam}")
            return
        
        # Maak school
        school = School(naam="Test School", actief=True)
        db.add(school)
        db.commit()
        db.refresh(school)
        
        # Maak leerkracht
        teacher = Teacher(naam="Test Leerkracht", school_id=school.id, actief=True)
        db.add(teacher)
        db.commit()
        db.refresh(teacher)
        
        # Maak klas
        klas = Class(naam="Groep 4A", groep=4, school_id=school.id, leerkracht_id=teacher.id, actief=True)
        db.add(klas)
        db.commit()
        db.refresh(klas)
        
        # Maak student
        student = Student(
            naam="Test Leerling",
            groep=4,
            klas_id=klas.id,
            actief=True
        )
        db.add(student)
        db.commit()
        db.refresh(student)
        
        print(f"✅ Test data aangemaakt:")
        print(f"   School ID: {school.id} - {school.naam}")
        print(f"   Teacher ID: {teacher.id} - {teacher.naam}")
        print(f"   Class ID: {klas.id} - {klas.naam}")
        print(f"   Student ID: {student.id} - {student.naam}")
        print(f"\n💡 Je kunt nu de frontend gebruiken met:")
        print(f"   - Student ID: {student.id}")
        print(f"   - Class ID: {klas.id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    setup_test_data()

