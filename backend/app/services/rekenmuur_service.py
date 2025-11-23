"""
Rekenmuur Service: Bereken en genereer rekenmuur visualisatie data
Gebaseerd op Bareka rekenmuur model met fases en blokken
"""
from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseTemplate, Phase, DiagnosticState
from app.models.student import Student


class RekenmuurService:
    """Service voor rekenmuur berekeningen en visualisatie"""
    
    @staticmethod
    def get_rekenmuur_for_student(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Genereer volledige rekenmuur data voor een student
        
        Returns:
        {
            "leerling_id": int,
            "blokken": [
                {
                    "id": str,
                    "naam": str,
                    "fase": str,
                    "status": str,  # groen/geel/blauw/oranje/paars/rood
                    "percentage": float,  # 0.0 to 1.0
                    "volgorde": int,
                    "is_geautomatiseerd": bool,
                    "laatste_oefening": datetime | null,
                    "persoonlijke_doeltijd": float | null
                }
            ],
            "totaal_geautomatiseerd": int,
            "totaal_in_progress": int,
            "totaal_nog_niet_begonnen": int,
            "fase_progressie": {
                "fase_1a": {"totaal": int, "geautomatiseerd": int, "percentage": float},
                "fase_1b": {...},
                "fase_2": {...},
                "fase_3": {...}
            }
        }
        """
        # Get student
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get all exercise templates ordered by phase and volgorde
        templates = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.actief == True
        ).order_by(ExerciseTemplate.fase, ExerciseTemplate.volgorde).all()
        
        # Get all learning paths for this student
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        # Create mapping: template_id -> learning_path
        path_map = {lp.oefening_template_id: lp for lp in learning_paths}
        
        # Build blocks
        blokken = []
        totaal_geautomatiseerd = 0
        totaal_in_progress = 0
        totaal_nog_niet_begonnen = 0
        
        fase_counts = {
            Phase.FASE_1A: {"totaal": 0, "geautomatiseerd": 0},
            Phase.FASE_1B: {"totaal": 0, "geautomatiseerd": 0},
            Phase.FASE_2: {"totaal": 0, "geautomatiseerd": 0},
            Phase.FASE_3: {"totaal": 0, "geautomatiseerd": 0}
        }
        
        for template in templates:
            leerpad = path_map.get(template.id)
            
            # Determine status
            if leerpad:
                status = leerpad.huidige_status.value
                is_geautomatiseerd = leerpad.is_geautomatiseerd
                percentage = leerpad.gemiddelde_juistheid if leerpad.gemiddelde_juistheid else 0.0
                laatste_oefening = leerpad.laatste_oefening_op
                persoonlijke_doeltijd = leerpad.persoonlijke_doeltijd
            else:
                status = DiagnosticState.ROOD.value
                is_geautomatiseerd = False
                percentage = 0.0
                laatste_oefening = None
                persoonlijke_doeltijd = None
            
            # Count statistics
            if is_geautomatiseerd:
                totaal_geautomatiseerd += 1
                fase_counts[template.fase]["geautomatiseerd"] += 1
            elif status != DiagnosticState.ROOD.value:
                totaal_in_progress += 1
            else:
                totaal_nog_niet_begonnen += 1
            
            fase_counts[template.fase]["totaal"] += 1
            
            blok = {
                "id": f"template_{template.id}",
                "naam": template.naam,
                "fase": template.fase.value,
                "status": status,
                "percentage": percentage,
                "volgorde": template.volgorde,
                "is_geautomatiseerd": is_geautomatiseerd,
                "laatste_oefening": laatste_oefening.isoformat() if laatste_oefening else None,
                "persoonlijke_doeltijd": persoonlijke_doeltijd,
                "oefening_type": template.oefening_type.value
            }
            
            blokken.append(blok)
        
        # Calculate fase progressie percentages
        fase_progressie = {}
        for fase, counts in fase_counts.items():
            totaal = counts["totaal"]
            geautomatiseerd = counts["geautomatiseerd"]
            percentage = (geautomatiseerd / totaal) if totaal > 0 else 0.0
            
            fase_progressie[fase.value] = {
                "totaal": totaal,
                "geautomatiseerd": geautomatiseerd,
                "percentage": percentage
            }
        
        return {
            "leerling_id": student_id,
            "leerling_naam": student.naam,
            "blokken": blokken,
            "totaal_geautomatiseerd": totaal_geautomatiseerd,
            "totaal_in_progress": totaal_in_progress,
            "totaal_nog_niet_begonnen": totaal_nog_niet_begonnen,
            "fase_progressie": fase_progressie,
            "totaal_blokken": len(blokken)
        }
    
    @staticmethod
    def get_rekenmuur_for_class(
        db: Session,
        class_id: int
    ) -> Dict:
        """
        Genereer rekenmuur overzicht voor een hele klas
        
        Returns aggregate statistics per fase
        """
        from app.models.student import Class
        
        klas = db.query(Class).filter(Class.id == class_id).first()
        if not klas:
            raise ValueError(f"Class {class_id} not found")
        
        # Get all students in class
        students = db.query(Student).filter(
            Student.klas_id == class_id,
            Student.actief == True
        ).all()
        
        if not students:
            return {
                "klas_id": class_id,
                "klas_naam": klas.naam,
                "aantal_leerlingen": 0,
                "fase_progressie": {},
                "gemiddelde_geautomatiseerd": 0
            }
        
        # Get all templates
        templates = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.actief == True
        ).all()
        
        # Aggregate statistics
        fase_totals = {
            Phase.FASE_1A: {"totaal": 0, "geautomatiseerd": 0},
            Phase.FASE_1B: {"totaal": 0, "geautomatiseerd": 0},
            Phase.FASE_2: {"totaal": 0, "geautomatiseerd": 0},
            Phase.FASE_3: {"totaal": 0, "geautomatiseerd": 0}
        }
        
        for template in templates:
            fase_totals[template.fase]["totaal"] += 1
        
        # Count automated per student
        total_automated_all_students = 0
        
        for student in students:
            learning_paths = db.query(LearningPath).filter(
                LearningPath.leerling_id == student.id,
                LearningPath.is_geautomatiseerd == True
            ).all()
            
            for lp in learning_paths:
                template = db.query(ExerciseTemplate).filter(
                    ExerciseTemplate.id == lp.oefening_template_id
                ).first()
                
                if template:
                    fase_totals[template.fase]["geautomatiseerd"] += 1
                    total_automated_all_students += 1
        
        # Calculate percentages
        fase_progressie = {}
        for fase, counts in fase_totals.items():
            totaal = counts["totaal"] * len(students)  # Total possible across all students
            geautomatiseerd = counts["geautomatiseerd"]
            percentage = (geautomatiseerd / totaal) if totaal > 0 else 0.0
            
            fase_progressie[fase.value] = {
                "totaal": counts["totaal"],
                "geautomatiseerd": geautomatiseerd,
                "percentage": percentage,
                "gemiddeld_per_leerling": geautomatiseerd / len(students) if students else 0
            }
        
        gemiddelde_geautomatiseerd = total_automated_all_students / len(students) if students else 0
        
        return {
            "klas_id": class_id,
            "klas_naam": klas.naam,
            "aantal_leerlingen": len(students),
            "fase_progressie": fase_progressie,
            "gemiddelde_geautomatiseerd": gemiddelde_geautomatiseerd,
            "totaal_geautomatiseerd": total_automated_all_students
        }
