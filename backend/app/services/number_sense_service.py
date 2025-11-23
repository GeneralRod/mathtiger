"""
Number Sense Service: Getalbegrip assessments en tracking
Parallel monitoring van getalbegrip naast automatisering
"""
import random
import uuid
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.learning_path import NumberSense, NumberSenseAssessmentType
from app.models.student import Student
from app.models.exercise import ExerciseTemplate


class NumberSenseService:
    """Service voor getalbegrip assessments"""
    
    @staticmethod
    def create_assessment(
        db: Session,
        student_id: int,
        assessment_type: str,
        oefening_template_id: Optional[int] = None
    ) -> Dict:
        """
        Maak een getalbegrip assessment aan
        
        Assessment types:
        - aantal_lijn: Toon getal op aantal-lijn
        - getalbeelden: Toon getal met getalbeelden
        - 10_raam: Toon getal in 10-raam
        - blokjes: Toon getal met blokjes
        - splitsen_visueel: Splitsen met visuele ondersteuning
        - tiental_overschrijding: Tiental overschrijding visualisatie
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get exercise template if provided
        template = None
        if oefening_template_id:
            template = db.query(ExerciseTemplate).filter(
                ExerciseTemplate.id == oefening_template_id
            ).first()
        
        # Generate assessment based on type
        if assessment_type == NumberSenseAssessmentType.BLOKJES.value:
            return NumberSenseService._generate_blokjes_assessment(student, template)
        elif assessment_type == NumberSenseAssessmentType.AANTAL_LIJN.value:
            return NumberSenseService._generate_aantal_lijn_assessment(student, template)
        elif assessment_type == NumberSenseAssessmentType.TIEN_RAAM.value:
            return NumberSenseService._generate_10_raam_assessment(student, template)
        elif assessment_type == NumberSenseAssessmentType.GETALBEELDEN.value:
            return NumberSenseService._generate_getalbeelden_assessment(student, template)
        elif assessment_type == NumberSenseAssessmentType.SPLITSEN_VISUEEL.value:
            return NumberSenseService._generate_splitsen_visueel_assessment(student, template)
        elif assessment_type == NumberSenseAssessmentType.TIENTAL_OVERSCHRIJDING.value:
            return NumberSenseService._generate_tiental_overschrijding_assessment(student, template)
        else:
            raise ValueError(f"Unknown assessment type: {assessment_type}")
    
    @staticmethod
    def _generate_blokjes_assessment(student: Student, template: Optional[ExerciseTemplate]) -> Dict:
        """Generate blokjes assessment: "Toon 3+4 met blokjes" """
        if template:
            # Use template range
            a = random.randint(template.min_waarde, template.max_waarde)
            b = random.randint(template.min_waarde, template.max_waarde)
        else:
            # Default range based on groep
            max_val = min(20, student.groep * 5)
            a = random.randint(1, max_val)
            b = random.randint(1, max_val)
        
        correct_antwoord = a + b
        
        return {
            "assessment_type": NumberSenseAssessmentType.BLOKJES.value,
            "vraag": f"Toon {a} + {b} met blokjes",
            "correct_antwoord": float(correct_antwoord),
            "visualisatie": {
                "type": "blokjes",
                "a": a,
                "b": b,
                "totaal": correct_antwoord
            },
            "instructie": "Sleep het juiste aantal blokjes naar het antwoord"
        }
    
    @staticmethod
    def _generate_aantal_lijn_assessment(student: Student, template: Optional[ExerciseTemplate]) -> Dict:
        """Generate aantal-lijn assessment"""
        if template:
            max_val = template.max_waarde
        else:
            max_val = min(100, student.groep * 20)
        
        getal = random.randint(1, max_val)
        
        return {
            "assessment_type": NumberSenseAssessmentType.AANTAL_LIJN.value,
            "vraag": f"Toon {getal} op de aantal-lijn",
            "correct_antwoord": float(getal),
            "visualisatie": {
                "type": "aantal_lijn",
                "min": 0,
                "max": max_val,
                "getal": getal
            },
            "instructie": "Klik op de juiste plek op de lijn"
        }
    
    @staticmethod
    def _generate_10_raam_assessment(student: Student, template: Optional[ExerciseTemplate]) -> Dict:
        """Generate 10-raam assessment"""
        if template:
            getal = random.randint(template.min_waarde, min(20, template.max_waarde))
        else:
            getal = random.randint(1, 20)
        
        volle_ramen = getal // 10
        rest = getal % 10
        
        return {
            "assessment_type": NumberSenseAssessmentType.TIEN_RAAM.value,
            "vraag": f"Toon {getal} in 10-ramen",
            "correct_antwoord": float(getal),
            "visualisatie": {
                "type": "10_raam",
                "getal": getal,
                "volle_ramen": volle_ramen,
                "rest": rest
            },
            "instructie": "Vul de 10-ramen in"
        }
    
    @staticmethod
    def _generate_getalbeelden_assessment(student: Student, template: Optional[ExerciseTemplate]) -> Dict:
        """Generate getalbeelden assessment"""
        if template:
            getal = random.randint(template.min_waarde, min(20, template.max_waarde))
        else:
            getal = random.randint(1, 20)
        
        return {
            "assessment_type": NumberSenseAssessmentType.GETALBEELDEN.value,
            "vraag": f"Hoeveel is dit?",
            "correct_antwoord": float(getal),
            "visualisatie": {
                "type": "getalbeelden",
                "getal": getal,
                "patroon": "dobbelsteen" if getal <= 6 else "stippen"
            },
            "instructie": "Tel het aantal stippen"
        }
    
    @staticmethod
    def _generate_splitsen_visueel_assessment(student: Student, template: Optional[ExerciseTemplate]) -> Dict:
        """Generate splitsen visueel assessment"""
        if template:
            totaal = random.randint(template.min_waarde, min(20, template.max_waarde))
        else:
            totaal = random.randint(5, 20)
        
        deel1 = random.randint(1, totaal - 1)
        deel2 = totaal - deel1
        
        return {
            "assessment_type": NumberSenseAssessmentType.SPLITSEN_VISUEEL.value,
            "vraag": f"{totaal} = ? + ?",
            "correct_antwoord": float(deel1),  # Or deel2, both are correct
            "visualisatie": {
                "type": "splitsen",
                "totaal": totaal,
                "deel1": deel1,
                "deel2": deel2
            },
            "instructie": "Sleep de blokjes om te splitsen"
        }
    
    @staticmethod
    def _generate_tiental_overschrijding_assessment(student: Student, template: Optional[ExerciseTemplate]) -> Dict:
        """Generate tiental overschrijding assessment"""
        # Example: 7 + 5 = 7 + 3 + 2 = 10 + 2 = 12
        a = random.randint(5, 9)
        b = random.randint(5, 9)
        correct_antwoord = a + b
        
        return {
            "assessment_type": NumberSenseAssessmentType.TIENTAL_OVERSCHRIJDING.value,
            "vraag": f"{a} + {b} = ?",
            "correct_antwoord": float(correct_antwoord),
            "visualisatie": {
                "type": "tiental_overschrijding",
                "a": a,
                "b": b,
                "stap1": f"{a} + {10 - a} = 10",
                "stap2": f"10 + {b - (10 - a)} = {correct_antwoord}"
            },
            "instructie": "Rond eerst af tot 10, tel dan de rest"
        }
    
    @staticmethod
    def submit_assessment(
        db: Session,
        student_id: int,
        assessment_data: Dict,
        gegeven_antwoord: float,
        oefening_template_id: Optional[int] = None
    ) -> NumberSense:
        """
        Submit assessment answer and create NumberSense record
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        correct_antwoord = assessment_data.get("correct_antwoord", 0)
        is_correct = abs(gegeven_antwoord - correct_antwoord) < 0.01
        
        # Calculate score (0.0 to 1.0)
        score = 1.0 if is_correct else 0.0
        
        # Create NumberSense record
        number_sense = NumberSense(
            leerling_id=student_id,
            oefening_template_id=oefening_template_id,
            getalbegrip_score=score,
            getalbegrip_type=assessment_data.get("assessment_type", "unknown"),
            assessment_type=assessment_data.get("assessment_type"),
            assessment_vraag=assessment_data.get("vraag"),
            assessment_resultaat=assessment_data.get("visualisatie"),
            correct_antwoord=correct_antwoord,
            gegeven_antwoord=gegeven_antwoord,
            is_correct=is_correct,
            sessie_id=str(uuid.uuid4())
        )
        
        db.add(number_sense)
        db.commit()
        db.refresh(number_sense)
        
        return number_sense
    
    @staticmethod
    def get_student_scores(
        db: Session,
        student_id: int,
        limit: int = 50
    ) -> List[NumberSense]:
        """Get recent number sense scores for a student"""
        return db.query(NumberSense).filter(
            NumberSense.leerling_id == student_id
        ).order_by(NumberSense.aangemaakt_op.desc()).limit(limit).all()
    
    @staticmethod
    def get_average_score(
        db: Session,
        student_id: int,
        days: int = 30
    ) -> Dict:
        """Get average number sense score over last N days"""
        cutoff = datetime.now() - timedelta(days=days)
        
        scores = db.query(NumberSense).filter(
            NumberSense.leerling_id == student_id,
            NumberSense.aangemaakt_op >= cutoff
        ).all()
        
        if not scores:
            return {
                "gemiddelde_score": 0.0,
                "aantal_assessments": 0,
                "percentage_correct": 0.0
            }
        
        gemiddelde = sum(s.getalbegrip_score for s in scores) / len(scores)
        correct = sum(1 for s in scores if s.is_correct)
        percentage = correct / len(scores) if scores else 0.0
        
        return {
            "gemiddelde_score": gemiddelde,
            "aantal_assessments": len(scores),
            "percentage_correct": percentage,
            "laatste_assessment": scores[0].aangemaakt_op.isoformat() if scores else None
        }
