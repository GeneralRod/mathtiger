"""
Script om een volledige klas met realistische testdata te simuleren
Genereert studenten, oefenresultaten, en leerpaden voor een gemiddelde klas
"""
import random
from datetime import datetime, timedelta
from app.database import SessionLocal, init_db
from app.models.student import Student, Class, School, Teacher
from app.models.exercise import ExerciseTemplate, Exercise, ExerciseResult, DiagnosticState
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseType, Phase

def simulate_class_data():
    """Simuleer een volledige klas met realistische data"""
    db = SessionLocal()
    
    try:
        # Initialize database
        init_db()
        
        print("=" * 60)
        print("Simuleren van klas data...")
        print("=" * 60)
        
        # Get or create school
        school = db.query(School).first()
        if not school:
            school = School(
                naam="Test Basisschool",
                plaats="Amsterdam",
                actief=True
            )
            db.add(school)
            db.flush()
            print(f"✓ School aangemaakt: {school.naam}")
        else:
            print(f"✓ School gevonden: {school.naam}")
        
        # Get or create teacher
        teacher = db.query(Teacher).first()
        if not teacher:
            teacher = Teacher(
                naam="Juf Jansen",
                email="juf.jansen@test.nl",
                school_id=school.id,
                actief=True
            )
            db.add(teacher)
            db.flush()
            print(f"✓ Leerkracht aangemaakt: {teacher.naam}")
        else:
            print(f"✓ Leerkracht gevonden: {teacher.naam}")
        
        # Get or create class
        klas = db.query(Class).filter(Class.groep == 4).first()
        if not klas:
            klas = Class(
                naam="Groep 4A",
                groep=4,
                school_id=school.id,
                leerkracht_id=teacher.id,
                actief=True
            )
            db.add(klas)
            db.flush()
            print(f"✓ Klas aangemaakt: {klas.naam}")
        else:
            print(f"✓ Klas gevonden: {klas.naam}")
        
        # Get exercise templates
        templates = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.actief == True
        ).order_by(ExerciseTemplate.volgorde).all()
        
        if not templates:
            print("⚠ Geen exercise templates gevonden! Run eerst migrate_seed_exercises.py")
            return
        
        print(f"✓ {len(templates)} exercise templates gevonden")
        
        # Student namen (Nederlandse namen voor realisme)
        student_namen = [
            "Emma", "Noah", "Sophie", "Lucas", "Anna", "Daan", "Eva", "Sem",
            "Mila", "Finn", "Julia", "Levi", "Sara", "Luuk", "Nora", "Milan",
            "Lotte", "Sam", "Olivia", "Max", "Saar", "Bram", "Lieke", "Thijs",
            "Fleur", "Jesse", "Roos", "Tim", "Iris", "Tom"
        ]
        
        # Skip bestaande studenten - maak gewoon nieuwe aan
        existing_students = db.query(Student).filter(Student.klas_id == klas.id).all()
        if existing_students:
            print(f"⚠ {len(existing_students)} bestaande studenten gevonden. Nieuwe studenten worden toegevoegd...")
        
        # Maak studenten aan
        created_students = []
        for i, naam in enumerate(student_namen[:25]):  # 25 studenten
            student = Student(
                naam=naam,
                groep=4,
                klas_id=klas.id,
                actief=True,
                persoonlijke_doeltijd_basis=random.uniform(4.0, 7.0)  # Variatie in snelheid
            )
            db.add(student)
            db.flush()
            created_students.append(student)
        
        db.commit()
        print(f"✓ {len(created_students)} studenten aangemaakt")
        
        # Simuleer resultaten voor elke student
        print("\n" + "=" * 60)
        print("Simuleren van oefenresultaten...")
        print("=" * 60)
        
        total_exercises = 0
        total_results = 0
        
        for student_idx, student in enumerate(created_students):
            # Bepaal student niveau (realistische verdeling)
            if student_idx < 5:  # Top 20% - snelle leerlingen
                student_level = "goed"
                accuracy_base = 0.85
                speed_multiplier = 0.7
            elif student_idx < 15:  # Midden 40% - gemiddelde leerlingen
                student_level = "gemiddeld"
                accuracy_base = 0.70
                speed_multiplier = 1.0
            elif student_idx < 22:  # Achter 30% - langzamere leerlingen
                student_level = "achter"
                accuracy_base = 0.55
                speed_multiplier = 1.5
            else:  # Laatste 10% - veel hulp nodig
                student_level = "veel_hulp"
                accuracy_base = 0.40
                speed_multiplier = 2.0
            
            # Genereer resultaten voor eerste 8 templates (basis niveau)
            for template_idx, template in enumerate(templates[:8]):
                # Bepaal hoeveel oefeningen deze student heeft gedaan
                if student_level == "goed":
                    num_exercises = random.randint(15, 25)
                elif student_level == "gemiddeld":
                    num_exercises = random.randint(10, 20)
                elif student_level == "achter":
                    num_exercises = random.randint(5, 15)
                else:
                    num_exercises = random.randint(3, 10)
                
                # Maak learning path aan
                learning_path = db.query(LearningPath).filter(
                    LearningPath.leerling_id == student.id,
                    LearningPath.oefening_template_id == template.id
                ).first()
                
                if not learning_path:
                    learning_path = LearningPath(
                        leerling_id=student.id,
                        oefening_template_id=template.id,
                        fase=template.fase,
                        huidige_status=DiagnosticState.ROOD,
                        aantal_pogingen=0,
                        aantal_correct=0,
                        gemiddelde_snelheid=0.0,
                        gemiddelde_juistheid=0.0,
                        is_geautomatiseerd=False
                    )
                    db.add(learning_path)
                    db.flush()
                
                # Genereer oefeningen en resultaten
                session_id = f"sim_session_{student.id}_{template.id}"
                correct_count = 0
                total_time = 0.0
                
                for ex_num in range(num_exercises):
                    # Genereer oefening
                    exercise = Exercise(
                        leerling_id=student.id,
                        template_id=template.id,
                        sessie_id=session_id,
                        vraag=f"{template.naam} oefening {ex_num + 1}",
                        correct_antwoord=random.randint(1, 20),  # Simplified
                        aangemaakt_op=datetime.now() - timedelta(days=random.randint(0, 30))
                    )
                    db.add(exercise)
                    db.flush()
                    total_exercises += 1
                    
                    # Bepaal of antwoord correct is (met variatie)
                    is_correct = random.random() < accuracy_base
                    if is_correct:
                        correct_count += 1
                    
                    # Genereer reactietijd (realistisch)
                    base_time = template.doeltijd_seconden
                    reaction_time = base_time * speed_multiplier * random.uniform(0.8, 1.5)
                    total_time += reaction_time
                    
                    # Bepaal diagnostische status voor dit resultaat
                    if is_correct and reaction_time < base_time * 1.2:
                        diag_status = DiagnosticState.GROEN
                    elif is_correct:
                        diag_status = DiagnosticState.GEEL
                    elif reaction_time < 3.0:
                        diag_status = DiagnosticState.PAARS
                    else:
                        diag_status = DiagnosticState.BLAUW
                    
                    # Maak resultaat aan
                    result = ExerciseResult(
                        oefening_id=exercise.id,
                        leerling_id=student.id,
                        gegeven_antwoord=exercise.correct_antwoord if is_correct else exercise.correct_antwoord + random.randint(-3, 3),
                        is_correct=is_correct,
                        reactietijd_seconden=reaction_time,
                        snelheid_score=1.0 - min(1.0, reaction_time / (base_time * 2)),
                        juistheid_score=1.0 if is_correct else 0.0,
                        diagnostische_status=diag_status,
                        sessie_id=session_id,
                        aantal_items_in_sessie=num_exercises
                    )
                    db.add(result)
                    total_results += 1
                
                # Update learning path
                avg_accuracy = correct_count / num_exercises if num_exercises > 0 else 0.0
                avg_speed = total_time / num_exercises if num_exercises > 0 else 0.0
                
                learning_path.aantal_pogingen = num_exercises
                learning_path.aantal_correct = correct_count
                learning_path.gemiddelde_juistheid = avg_accuracy
                learning_path.gemiddelde_snelheid = avg_speed
                learning_path.laatste_oefening_op = datetime.now() - timedelta(days=random.randint(0, 7))
                
                # Bepaal diagnostische status
                if avg_accuracy >= 0.9 and avg_speed <= template.doeltijd_seconden * 1.2:
                    learning_path.huidige_status = DiagnosticState.GROEN
                    learning_path.is_geautomatiseerd = True
                    learning_path.automatiseerd_op = datetime.now() - timedelta(days=random.randint(1, 14))
                elif avg_accuracy >= 0.7:
                    learning_path.huidige_status = DiagnosticState.GEEL if avg_speed > template.doeltijd_seconden * 1.2 else DiagnosticState.GROEN
                elif avg_accuracy >= 0.5:
                    learning_path.huidige_status = DiagnosticState.BLAUW
                else:
                    learning_path.huidige_status = DiagnosticState.ROOD
                
                db.add(learning_path)
            
            if (student_idx + 1) % 5 == 0:
                print(f"  ✓ {student_idx + 1}/{len(created_students)} studenten verwerkt...")
        
        db.commit()
        
        print("\n" + "=" * 60)
        print("✓ Simulatie voltooid!")
        print("=" * 60)
        print(f"  - {len(created_students)} studenten")
        print(f"  - {total_exercises} oefeningen gegenereerd")
        print(f"  - {total_results} resultaten gegenereerd")
        print(f"  - Klas ID: {klas.id}")
        print(f"  - School ID: {school.id}")
        print("\nJe kunt nu de Teacher Dashboard bekijken met class_id={klas.id}")
        print("=" * 60)
        
    except Exception as e:
        db.rollback()
        print(f"\n✗ Error tijdens simulatie: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    simulate_class_data()

