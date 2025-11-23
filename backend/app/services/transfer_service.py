"""
Transfer Service: Voortgangsoverdracht tussen groepen/scholen
"""
from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.student import Student, Class
from app.models.learning_path import LearningPath
from app.models.motivation import Diploma
from app.services.report_generator import ReportGeneratorService


class TransferService:
    """Service voor voortgangsoverdracht"""
    
    @staticmethod
    def transfer_student(
        db: Session,
        student_id: int,
        new_class_id: int,
        transfer_reason: str = "groepsovergang"
    ) -> Dict:
        """
        Transfer student naar nieuwe klas/groep
        Behoudt volledige leerpad historie
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        new_class = db.query(Class).filter(Class.id == new_class_id).first()
        if not new_class:
            raise ValueError(f"Class {new_class_id} not found")
        
        old_class_id = student.klas_id
        
        # Generate transfer report
        transfer_report = ReportGeneratorService.generate_teacher_transfer_report(db, student_id)
        
        # Update student class
        student.klas_id = new_class_id
        student.bijgewerkt_op = datetime.now()
        
        db.commit()
        
        # Get all learning paths (these are preserved automatically)
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        return {
            "message": "Student successfully transferred",
            "leerling_id": student_id,
            "leerling_naam": student.naam,
            "oude_klas_id": old_class_id,
            "nieuwe_klas_id": new_class_id,
            "nieuwe_klas_naam": new_class.naam,
            "transfer_reason": transfer_reason,
            "transfer_datum": datetime.now().isoformat(),
            "behouden_leerpaden": len(learning_paths),
            "transfer_rapport": transfer_report
        }
    
    @staticmethod
    def bulk_transfer_students(
        db: Session,
        student_ids: List[int],
        new_class_id: int,
        transfer_reason: str = "groepsovergang"
    ) -> Dict:
        """
        Transfer meerdere leerlingen tegelijk
        """
        new_class = db.query(Class).filter(Class.id == new_class_id).first()
        if not new_class:
            raise ValueError(f"Class {new_class_id} not found")
        
        transferred = []
        errors = []
        
        for student_id in student_ids:
            try:
                result = TransferService.transfer_student(
                    db, student_id, new_class_id, transfer_reason
                )
                transferred.append(result)
            except Exception as e:
                errors.append({
                    "leerling_id": student_id,
                    "error": str(e)
                })
        
        return {
            "message": f"Bulk transfer completed: {len(transferred)} successful, {len(errors)} errors",
            "nieuwe_klas_id": new_class_id,
            "nieuwe_klas_naam": new_class.naam,
            "transferred": transferred,
            "errors": errors
        }
    
    @staticmethod
    def generate_transfer_evaluation(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Genereer evaluatie rapport voor transfer
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get transfer report
        transfer_report = ReportGeneratorService.generate_teacher_transfer_report(db, student_id)
        
        # Get summary statistics
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        automated_count = sum(1 for lp in learning_paths if lp.is_geautomatiseerd)
        total_count = len(learning_paths)
        
        diplomas = db.query(Diploma).filter(
            Diploma.leerling_id == student_id
        ).all()
        
        return {
            "leerling_id": student_id,
            "leerling_naam": student.naam,
            "groep": student.groep,
            "evaluatie_datum": datetime.now().isoformat(),
            "samenvatting": {
                "geautomatiseerde_doelen": automated_count,
                "totaal_doelen": total_count,
                "percentage_geautomatiseerd": (automated_count / total_count * 100) if total_count > 0 else 0,
                "aantal_diplomas": len(diplomas)
            },
            "volledige_rapport": transfer_report,
            "aanbevelingen": [
                "Behoud huidige leerpad voortgang",
                "Continue monitoring van speciale behoeften",
                "Regelmatige evaluatie van persoonlijke doeltijden"
            ]
        }
    
    @staticmethod
    def export_student_data(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Export alle student data voor overdracht naar andere school/system
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get all related data
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id
        ).all()
        
        diplomas = db.query(Diploma).filter(
            Diploma.leerling_id == student_id
        ).all()
        
        from app.models.exercise import ExerciseResult
        exercise_results = db.query(ExerciseResult).filter(
            ExerciseResult.leerling_id == student_id
        ).limit(1000).all()  # Limit to prevent huge exports
        
        from app.models.learning_path import NumberSense
        number_sense = db.query(NumberSense).filter(
            NumberSense.leerling_id == student_id
        ).all()
        
        from app.models.ml_prediction import MLPrediction
        ml_predictions = db.query(MLPrediction).filter(
            MLPrediction.leerling_id == student_id
        ).all()
        
        return {
            "export_datum": datetime.now().isoformat(),
            "leerling_basisdata": {
                "id": student.id,
                "naam": student.naam,
                "groep": student.groep,
                "persoonlijke_doeltijd_basis": student.persoonlijke_doeltijd_basis,
                "leersnelheid_factor": student.leersnelheid_factor,
                "speciale_behoeften": {
                    "heeft_werkgeheugen_issues": student.heeft_werkgeheugen_issues,
                    "heeft_dyscalculie_verdacht": student.heeft_dyscalculie_verdacht,
                    "heeft_motorische_vertraging": student.heeft_motorische_vertraging,
                    "heeft_taalbarriere": student.heeft_taalbarriere
                },
                "voorkeuren": {
                    "voorkeur_taal": student.voorkeur_taal,
                    "voorkeur_input_type": student.voorkeur_input_type
                }
            },
            "leerpaden": [
                {
                    "oefening_template_id": lp.oefening_template_id,
                    "huidige_status": lp.huidige_status.value,
                    "fase": lp.fase.value,
                    "gemiddelde_snelheid": lp.gemiddelde_snelheid,
                    "gemiddelde_juistheid": lp.gemiddelde_juistheid,
                    "aantal_pogingen": lp.aantal_pogingen,
                    "aantal_correct": lp.aantal_correct,
                    "is_geautomatiseerd": lp.is_geautomatiseerd,
                    "automatiseerd_op": lp.automatiseerd_op.isoformat() if lp.automatiseerd_op else None
                }
                for lp in learning_paths
            ],
            "diplomas": [
                {
                    "type": d.diploma_type,
                    "behaald_op": d.behaald_op.isoformat()
                }
                for d in diplomas
            ],
            "oefenresultaten_sample": [
                {
                    "is_correct": r.is_correct,
                    "reactietijd": r.reactietijd_seconden,
                    "diagnostische_status": r.diagnostische_status,
                    "datum": r.aangemaakt_op.isoformat()
                }
                for r in exercise_results
            ],
            "getalbegrip_scores": [
                {
                    "type": ns.assessment_type,
                    "score": ns.getalbegrip_score,
                    "datum": ns.aangemaakt_op.isoformat()
                }
                for ns in number_sense
            ],
            "ml_predictions": [
                {
                    "type": p.prediction_type,
                    "confidence": p.confidence_score,
                    "is_geverifieerd": p.is_geverifieerd,
                    "datum": p.aangemaakt_op.isoformat()
                }
                for p in ml_predictions
            ]
        }

