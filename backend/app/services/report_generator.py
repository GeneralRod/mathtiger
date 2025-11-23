"""
Report Generator Service: Genereer rapporten voor verschillende stakeholders
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.student import Student
from app.models.learning_path import LearningPath
from app.models.motivation import Diploma
from app.models.ml_prediction import MLPrediction
from app.services.rekenmuur_service import RekenmuurService
from app.services.ml_diagnostics import MLDiagnosticsService


class ReportGeneratorService:
    """Service voor rapport generatie"""
    
    @staticmethod
    def generate_parent_report(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Genereer ouder rapport: "Wat kan je kind? Wat is volgende stap?"
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get rekenmuur
        try:
            rekenmuur = RekenmuurService.get_rekenmuur_for_student(db, student_id)
        except:
            rekenmuur = {
                "totaal_geautomatiseerd": 0,
                "totaal_blokken": 0,
                "fase_progressie": {}
            }
        
        # Get recent diplomas
        recent_diplomas = db.query(Diploma).filter(
            Diploma.leerling_id == student_id
        ).order_by(Diploma.behaald_op.desc()).limit(5).all()
        
        # Get learning paths summary
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        automated = [lp for lp in learning_paths if lp.is_geautomatiseerd]
        in_progress = [lp for lp in learning_paths if lp.huidige_status.value != "rood" and not lp.is_geautomatiseerd]
        
        # Get next steps (not yet started or in progress)
        next_steps = [lp for lp in learning_paths if lp.huidige_status.value == "rood"][:5]
        
        return {
            "rapport_type": "ouder",
            "leerling_naam": student.naam,
            "groep": student.groep,
            "datum": datetime.now().isoformat(),
            "wat_kan_je_kind": {
                "geautomatiseerd": len(automated),
                "in_progress": len(in_progress),
                "rekenmuur_percentage": (rekenmuur["totaal_geautomatiseerd"] / rekenmuur["totaal_blokken"] * 100) if rekenmuur["totaal_blokken"] > 0 else 0,
                "diplomas": [
                    {
                        "type": d.diploma_type,
                        "behaald_op": d.behaald_op.isoformat()
                    }
                    for d in recent_diplomas
                ]
            },
            "volgende_stappen": [
                {
                    "oefening": lp.oefening_template.naam if lp.oefening_template else "Onbekend",
                    "fase": lp.fase.value,
                    "status": "Nog niet begonnen"
                }
                for lp in next_steps
            ],
            "tips_voor_thuis": [
                "Oefen 5-10 minuten per dag",
                "Gebruik alledaagse situaties (appels, snoepjes)",
                "Geef complimenten voor inspanning",
                "Maak het leuk met spelletjes"
            ]
        }
    
    @staticmethod
    def generate_teacher_transfer_report(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Genereer leerkracht overdracht rapport: "Hier staat je kind bij overgang"
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get full rekenmuur
        try:
            rekenmuur = RekenmuurService.get_rekenmuur_for_student(db, student_id)
        except:
            rekenmuur = {
                "blokken": [],
                "fase_progressie": {}
            }
        
        # Get all learning paths with details
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        # Get ML predictions
        ml_predictions = db.query(MLPrediction).filter(
            MLPrediction.leerling_id == student_id,
            MLPrediction.is_geverifieerd == True
        ).all()
        
        # Get special needs flags
        special_needs = {
            "heeft_werkgeheugen_issues": student.heeft_werkgeheugen_issues,
            "heeft_dyscalculie_verdacht": student.heeft_dyscalculie_verdacht,
            "heeft_motorische_vertraging": student.heeft_motorische_vertraging,
            "heeft_taalbarriere": student.heeft_taalbarriere
        }
        
        return {
            "rapport_type": "leerkracht_overdracht",
            "leerling_naam": student.naam,
            "groep": student.groep,
            "datum": datetime.now().isoformat(),
            "rekenmuur_samenvatting": {
                "totaal_geautomatiseerd": rekenmuur.get("totaal_geautomatiseerd", 0),
                "totaal_blokken": rekenmuur.get("totaal_blokken", 0),
                "fase_progressie": rekenmuur.get("fase_progressie", {})
            },
            "leerpaden_details": [
                {
                    "oefening": lp.oefening_template.naam if lp.oefening_template else "Onbekend",
                    "fase": lp.fase.value,
                    "status": lp.huidige_status.value,
                    "is_geautomatiseerd": lp.is_geautomatiseerd,
                    "gemiddelde_snelheid": lp.gemiddelde_snelheid,
                    "gemiddelde_juistheid": lp.gemiddelde_juistheid,
                    "aantal_pogingen": lp.aantal_pogingen
                }
                for lp in learning_paths[:20]  # Limit to 20 most relevant
            ],
            "ml_insights": [
                {
                    "type": p.prediction_type,
                    "confidence": p.confidence_score,
                    "aanbeveling": p.aanbevolen_interventie,
                    "is_juist": p.is_juist
                }
                for p in ml_predictions
            ],
            "speciale_behoeften": special_needs,
            "persoonlijke_instellingen": {
                "persoonlijke_doeltijd_basis": student.persoonlijke_doeltijd_basis,
                "leersnelheid_factor": student.leersnelheid_factor,
                "voorkeur_taal": student.voorkeur_taal,
                "voorkeur_input_type": student.voorkeur_input_type
            }
        }
    
    @staticmethod
    def generate_remedial_support_report(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Genereer remedial support rapport: "Dyscalculie verdacht - alle data"
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Run ML diagnostics
        ml_predictions = MLDiagnosticsService.analyze_student(db, student_id)
        
        # Get all learning paths
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        # Get all exercise results
        from app.models.exercise import ExerciseResult
        exercise_results = db.query(ExerciseResult).filter(
            ExerciseResult.leerling_id == student_id
        ).order_by(ExerciseResult.aangemaakt_op.desc()).limit(100).all()
        
        # Get number sense assessments
        from app.models.learning_path import NumberSense
        number_sense = db.query(NumberSense).filter(
            NumberSense.leerling_id == student_id
        ).all()
        
        return {
            "rapport_type": "remedial_support",
            "leerling_naam": student.naam,
            "groep": student.groep,
            "datum": datetime.now().isoformat(),
            "ml_diagnostiek": ml_predictions,
            "leerpaden_compleet": [
                {
                    "oefening": lp.oefening_template.naam if lp.oefening_template else "Onbekend",
                    "fase": lp.fase.value,
                    "status": lp.huidige_status.value,
                    "gemiddelde_snelheid": lp.gemiddelde_snelheid,
                    "gemiddelde_juistheid": lp.gemiddelde_juistheid,
                    "aantal_pogingen": lp.aantal_pogingen,
                    "aantal_correct": lp.aantal_correct,
                    "is_geautomatiseerd": lp.is_geautomatiseerd,
                    "automatiseerd_op": lp.automatiseerd_op.isoformat() if lp.automatiseerd_op else None
                }
                for lp in learning_paths
            ],
            "oefenresultaten_sample": [
                {
                    "is_correct": r.is_correct,
                    "reactietijd": r.reactietijd_seconden,
                    "diagnostische_status": r.diagnostische_status,
                    "fout_type": r.fout_type,
                    "datum": r.aangemaakt_op.isoformat()
                }
                for r in exercise_results[:50]
            ],
            "getalbegrip_assessments": [
                {
                    "type": ns.assessment_type,
                    "score": ns.getalbegrip_score,
                    "is_correct": ns.is_correct,
                    "datum": ns.aangemaakt_op.isoformat()
                }
                for ns in number_sense
            ],
            "speciale_behoeften": {
                "heeft_werkgeheugen_issues": student.heeft_werkgeheugen_issues,
                "heeft_dyscalculie_verdacht": student.heeft_dyscalculie_verdacht,
                "heeft_motorische_vertraging": student.heeft_motorische_vertraging,
                "heeft_taalbarriere": student.heeft_taalbarriere
            }
        }

