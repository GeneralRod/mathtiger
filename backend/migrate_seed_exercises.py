"""
Migration script to seed exercise templates based on Bareka rekenmuur phases
"""
from app.database import SessionLocal, init_db
from app.models.exercise import ExerciseTemplate, ExerciseType, Phase

def seed_exercise_templates():
    """Seed the database with exercise templates"""
    db = SessionLocal()
    
    try:
        # Check if templates already exist
        existing = db.query(ExerciseTemplate).first()
        if existing:
            print("Exercise templates already exist. Skipping seed.")
            return
        
        templates = [
            # FASE 1A (Groep 3)
            {
                "oefening_type": ExerciseType.SPLITSEN_TOT_10,
                "fase": Phase.FASE_1A,
                "naam": "Splitsen tot 10",
                "beschrijving": "Splitsen van getallen tot 10",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 5.0,
                "volgorde": 1,
                "vereiste_oefeningen": None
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
                "vereiste_oefeningen": [ExerciseType.SPLITSEN_TOT_10.value]
            },
            {
                "oefening_type": ExerciseType.AFTREKKEN_TOT_10,
                "fase": Phase.FASE_1A,
                "naam": "Aftrekken tot 10",
                "beschrijving": "Aftrekken van getallen tot 10",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 5.0,
                "volgorde": 3,
                "vereiste_oefeningen": [ExerciseType.OPTELLEN_TOT_10.value]
            },
            
            # FASE 1B (Groep 4)
            {
                "oefening_type": ExerciseType.OPTELLEN_TOT_20,
                "fase": Phase.FASE_1B,
                "naam": "Optellen tot 20",
                "beschrijving": "Optellen van getallen tot 20",
                "min_waarde": 1,
                "max_waarde": 20,
                "doeltijd_seconden": 5.0,
                "volgorde": 4,
                "vereiste_oefeningen": [ExerciseType.OPTELLEN_TOT_10.value, ExerciseType.AFTREKKEN_TOT_10.value]
            },
            {
                "oefening_type": ExerciseType.AFTREKKEN_TOT_20,
                "fase": Phase.FASE_1B,
                "naam": "Aftrekken tot 20",
                "beschrijving": "Aftrekken van getallen tot 20",
                "min_waarde": 1,
                "max_waarde": 20,
                "doeltijd_seconden": 5.0,
                "volgorde": 5,
                "vereiste_oefeningen": [ExerciseType.OPTELLEN_TOT_20.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_2,
                "fase": Phase.FASE_1B,
                "naam": "Tafel van 2",
                "beschrijving": "Vermenigvuldigen met 2",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 6,
                "vereiste_oefeningen": [ExerciseType.OPTELLEN_TOT_20.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_5,
                "fase": Phase.FASE_1B,
                "naam": "Tafel van 5",
                "beschrijving": "Vermenigvuldigen met 5",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 7,
                "vereiste_oefeningen": [ExerciseType.TAFEL_2.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_10,
                "fase": Phase.FASE_1B,
                "naam": "Tafel van 10",
                "beschrijving": "Vermenigvuldigen met 10",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 8,
                "vereiste_oefeningen": [ExerciseType.TAFEL_5.value]
            },
            
            # FASE 2 (Groep 5)
            {
                "oefening_type": ExerciseType.TAFEL_3,
                "fase": Phase.FASE_2,
                "naam": "Tafel van 3",
                "beschrijving": "Vermenigvuldigen met 3",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 9,
                "vereiste_oefeningen": [ExerciseType.TAFEL_2.value, ExerciseType.TAFEL_5.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_4,
                "fase": Phase.FASE_2,
                "naam": "Tafel van 4",
                "beschrijving": "Vermenigvuldigen met 4",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 10,
                "vereiste_oefeningen": [ExerciseType.TAFEL_2.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_6,
                "fase": Phase.FASE_2,
                "naam": "Tafel van 6",
                "beschrijving": "Vermenigvuldigen met 6",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 11,
                "vereiste_oefeningen": [ExerciseType.TAFEL_3.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_7,
                "fase": Phase.FASE_2,
                "naam": "Tafel van 7",
                "beschrijving": "Vermenigvuldigen met 7",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 12,
                "vereiste_oefeningen": [ExerciseType.TAFEL_6.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_8,
                "fase": Phase.FASE_2,
                "naam": "Tafel van 8",
                "beschrijving": "Vermenigvuldigen met 8",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 13,
                "vereiste_oefeningen": [ExerciseType.TAFEL_4.value]
            },
            {
                "oefening_type": ExerciseType.TAFEL_9,
                "fase": Phase.FASE_2,
                "naam": "Tafel van 9",
                "beschrijving": "Vermenigvuldigen met 9",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 14,
                "vereiste_oefeningen": [ExerciseType.TAFEL_8.value]
            },
            {
                "oefening_type": ExerciseType.OPTELLEN_TOT_100,
                "fase": Phase.FASE_2,
                "naam": "Optellen tot 100",
                "beschrijving": "Optellen van getallen tot 100",
                "min_waarde": 1,
                "max_waarde": 100,
                "doeltijd_seconden": 6.0,
                "volgorde": 15,
                "vereiste_oefeningen": [ExerciseType.OPTELLEN_TOT_20.value]
            },
            {
                "oefening_type": ExerciseType.AFTREKKEN_TOT_100,
                "fase": Phase.FASE_2,
                "naam": "Aftrekken tot 100",
                "beschrijving": "Aftrekken van getallen tot 100",
                "min_waarde": 1,
                "max_waarde": 100,
                "doeltijd_seconden": 6.0,
                "volgorde": 16,
                "vereiste_oefeningen": [ExerciseType.AFTREKKEN_TOT_20.value, ExerciseType.OPTELLEN_TOT_100.value]
            },
            
            # FASE 3 (Groep 6-8) - Deeltafels and advanced
            {
                "oefening_type": ExerciseType.DEELTAFEL_2,
                "fase": Phase.FASE_3,
                "naam": "Deeltafel van 2",
                "beschrijving": "Delen door 2",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 17,
                "vereiste_oefeningen": [ExerciseType.TAFEL_2.value]
            },
            {
                "oefening_type": ExerciseType.DEELTAFEL_5,
                "fase": Phase.FASE_3,
                "naam": "Deeltafel van 5",
                "beschrijving": "Delen door 5",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 18,
                "vereiste_oefeningen": [ExerciseType.TAFEL_5.value]
            },
            {
                "oefening_type": ExerciseType.DEELTAFEL_10,
                "fase": Phase.FASE_3,
                "naam": "Deeltafel van 10",
                "beschrijving": "Delen door 10",
                "min_waarde": 1,
                "max_waarde": 10,
                "doeltijd_seconden": 4.0,
                "volgorde": 19,
                "vereiste_oefeningen": [ExerciseType.TAFEL_10.value]
            },
        ]
        
        for template_data in templates:
            template = ExerciseTemplate(**template_data)
            db.add(template)
        
        db.commit()
        print(f"Successfully seeded {len(templates)} exercise templates")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding exercise templates: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    seed_exercise_templates()

