"""
Dyscalculia Service: Speciale support voor dyscalculie
"""
from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.student import Student
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseTemplate
from app.services.ml_diagnostics import MLDiagnosticsService


class DyscalculiaService:
    """Service voor dyscalculie support"""
    
    @staticmethod
    def assess_dyscalculia_risk(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Voer dyscalculie assessment uit
        Extra diagnostiek: subitizing snelheid toetsen
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Run ML diagnostics
        ml_predictions = MLDiagnosticsService.analyze_student(db, student_id)
        
        dyscalculie_prediction = next(
            (p for p in ml_predictions if p["type"] == "dyscalculie_verdacht"),
            None
        )
        
        # Get learning paths for additional analysis
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        # Calculate subitizing indicators
        # (In production, would have actual subitizing tests)
        avg_speed = sum(lp.gemiddelde_snelheid for lp in learning_paths if lp.gemiddelde_snelheid) / len([lp for lp in learning_paths if lp.gemiddelde_snelheid]) if learning_paths else 0
        avg_accuracy = sum(lp.gemiddelde_juistheid for lp in learning_paths if lp.gemiddelde_juistheid) / len([lp for lp in learning_paths if lp.gemiddelde_juistheid]) if learning_paths else 0
        
        risk_score = 0.0
        if dyscalculie_prediction:
            risk_score = dyscalculie_prediction["confidence_score"]
        
        # Additional indicators
        if avg_speed > 10.0:
            risk_score = min(1.0, risk_score + 0.1)
        if avg_accuracy < 0.65:
            risk_score = min(1.0, risk_score + 0.15)
        
        return {
            "leerling_id": student_id,
            "risk_score": risk_score,
            "ml_prediction": dyscalculie_prediction,
            "indicators": {
                "gemiddelde_snelheid": avg_speed,
                "gemiddelde_juistheid": avg_accuracy,
                "aantal_leerpaden": len(learning_paths)
            },
            "aanbeveling": "Aanrader: Specialistische diagnostiek voor dyscalculie" if risk_score > 0.6 else "Continue monitoring"
        }
    
    @staticmethod
    def get_adapted_exercises(
        db: Session,
        student_id: int,
        aantal_oefeningen: int = 5
    ) -> List[Dict]:
        """
        Genereer aangepaste oefeningen voor dyscalculie
        - Meer herhaling
        - Langzamer tempo
        - Extra visuele ondersteuning
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get current learning paths
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.huidige_status.value != "rood"
        ).limit(aantal_oefeningen).all()
        
        adapted_exercises = []
        for lp in learning_paths:
            template = lp.oefening_template
            if not template:
                continue
            
            adapted_exercises.append({
                "template_id": template.id,
                "template_naam": template.naam,
                "aangepast_voor": "dyscalculie",
                "aanpassingen": {
                    "extra_visuele_ondersteuning": True,
                    "langzamer_tempo": True,
                    "meer_herhaling": True,
                    "kleinere_stappen": True
                },
                "instructies": "Gebruik visuele hulpmiddelen (blokjes, aantal-lijn) bij het rekenen"
            })
        
        return adapted_exercises
    
    @staticmethod
    def update_student_dyscalculia_flag(
        db: Session,
        student_id: int,
        heeft_dyscalculie: bool
    ) -> Student:
        """Update dyscalculie flag voor student"""
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        student.heeft_dyscalculie_verdacht = heeft_dyscalculie
        db.commit()
        db.refresh(student)
        
        return student

