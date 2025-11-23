"""
Motivation Service: Drie-lagen motivatie systeem
- Laag 1: Intrinsieke motivatie (rekenmuur progressie, persoonlijke doeltijd)
- Laag 2: Sociale motivatie (klas challenges, collective progress)
- Laag 3: Externe motivatie (diploma's, leerkracht berichten)
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.motivation import Diploma, DiplomaType, TeacherMessage, ClassChallenge
from app.models.student import Student, Class
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseTemplate, ExerciseType, DiagnosticState
from app.models.exercise import ExerciseResult


class MotivationService:
    """Service voor motivatie systeem"""
    
    @staticmethod
    def get_student_summary(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Haal motivatie samenvatting op voor een student
        Combineert alle drie motivatie lagen
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Laag 1: Intrinsieke motivatie
        # Get rekenmuur progress
        from app.services.rekenmuur_service import RekenmuurService
        rekenmuur = RekenmuurService.get_rekenmuur_for_student(db, student_id)
        
        # Count recent improvements
        recent_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.bijgewerkt_op >= datetime.now() - timedelta(days=7)
        ).all()
        
        recent_improvements = sum(1 for lp in recent_paths if lp.huidige_status == DiagnosticState.GROEN)
        
        # Laag 2: Sociale motivatie
        klas = None
        class_challenge = None
        if student.klas_id:
            klas = db.query(Class).filter(Class.id == student.klas_id).first()
            if klas:
                # Get active challenge
                class_challenge = db.query(ClassChallenge).filter(
                    ClassChallenge.klas_id == klas.id,
                    ClassChallenge.is_voltooid == False
                ).order_by(ClassChallenge.aangemaakt_op.desc()).first()
        
        # Laag 3: Externe motivatie
        diplomas = db.query(Diploma).filter(
            Diploma.leerling_id == student_id
        ).order_by(Diploma.behaald_op.desc()).limit(5).all()
        
        unread_messages = db.query(TeacherMessage).filter(
            TeacherMessage.leerling_id == student_id,
            TeacherMessage.is_gelezen == False
        ).count()
        
        return {
            "leerling_id": student_id,
            "intrinsieke_motivatie": {
                "rekenmuur_progress": {
                    "geautomatiseerd": rekenmuur["totaal_geautomatiseerd"],
                    "totaal": rekenmuur["totaal_blokken"],
                    "percentage": (rekenmuur["totaal_geautomatiseerd"] / rekenmuur["totaal_blokken"]) * 100 if rekenmuur["totaal_blokken"] > 0 else 0
                },
                "recente_verbeteringen": recent_improvements,
                "persoonlijke_doeltijd_berekend": student.persoonlijke_doeltijd_basis
            },
            "sociale_motivatie": {
                "klas_challenge": {
                    "naam": class_challenge.naam if class_challenge else None,
                    "progress": (class_challenge.huidige_aantal_oefeningen / class_challenge.doel_aantal_oefeningen * 100) if class_challenge else None,
                    "doel": class_challenge.doel_aantal_oefeningen if class_challenge else None,
                    "huidig": class_challenge.huidige_aantal_oefeningen if class_challenge else None
                } if class_challenge else None
            },
            "externe_motivatie": {
                "diplomas": [
                    {
                        "id": d.id,
                        "type": d.diploma_type,
                        "behaald_op": d.behaald_op.isoformat(),
                        "beschrijving": d.beschrijving
                    }
                    for d in diplomas
                ],
                "ongelezen_berichten": unread_messages
            }
        }
    
    @staticmethod
    def get_class_challenge(
        db: Session,
        class_id: int
    ) -> Optional[Dict]:
        """Haal actieve klas challenge op"""
        challenge = db.query(ClassChallenge).filter(
            ClassChallenge.klas_id == class_id,
            ClassChallenge.is_voltooid == False
        ).order_by(ClassChallenge.aangemaakt_op.desc()).first()
        
        if not challenge:
            return None
        
        # Get all students in class
        students = db.query(Student).filter(
            Student.klas_id == class_id,
            Student.actief == True
        ).all()
        
        # Count total exercises done by class this week
        week_start = datetime.now() - timedelta(days=7)
        total_exercises = db.query(ExerciseResult).join(Student).filter(
            Student.klas_id == class_id,
            ExerciseResult.aangemaakt_op >= week_start
        ).count()
        
        challenge.huidige_aantal_oefeningen = total_exercises
        db.commit()
        
        progress_percentage = (challenge.huidige_aantal_oefeningen / challenge.doel_aantal_oefeningen * 100) if challenge.doel_aantal_oefeningen > 0 else 0
        
        return {
            "id": challenge.id,
            "naam": challenge.naam,
            "beschrijving": challenge.beschrijving,
            "doel_aantal_oefeningen": challenge.doel_aantal_oefeningen,
            "huidige_aantal_oefeningen": challenge.huidige_aantal_oefeningen,
            "progress_percentage": progress_percentage,
            "thema": challenge.thema,
            "beloning": challenge.beloning,
            "start_datum": challenge.start_datum.isoformat(),
            "aantal_leerlingen": len(students)
        }
    
    @staticmethod
    def check_diploma_eligibility(
        db: Session,
        student_id: int
    ) -> List[Dict]:
        """
        Check welke diploma's een student kan behalen
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get all learning paths
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.is_geautomatiseerd == True
        ).all()
        
        # Get already earned diplomas
        earned_diplomas = db.query(Diploma).filter(
            Diploma.leerling_id == student_id
        ).all()
        earned_types = {d.diploma_type for d in earned_diplomas}
        
        eligible = []
        
        # Check TAFELS_TOT_10
        if DiplomaType.TAFELS_TOT_10.value not in earned_types:
            # Simplified check: if student has automated paths in fase 1b or 2
            if any(lp.fase.value in ["fase_1b", "fase_2"] and lp.is_geautomatiseerd for lp in learning_paths):
                eligible.append({
                    "type": DiplomaType.TAFELS_TOT_10.value,
                    "naam": "Diploma: Tafels tot 10",
                    "beschrijving": "Je hebt alle tafels tot 10 geautomatiseerd!",
                    "criteria": "Tafels van 2, 5, 10 geautomatiseerd"
                })
        
        # Check OPTELLEN_TOT_20
        if DiplomaType.OPTELLEN_TOT_20.value not in earned_types:
            # Check if student has automated optellen tot 20
            optellen_20_paths = [lp for lp in learning_paths 
                                if lp.is_geautomatiseerd and 
                                lp.fase.value in ["fase_1a", "fase_1b"]]
            if len(optellen_20_paths) >= 3:  # At least 3 automated paths in early phases
                eligible.append({
                    "type": DiplomaType.OPTELLEN_TOT_20.value,
                    "naam": "Diploma: Optellen tot 20",
                    "beschrijving": "Je hebt optellen tot 20 geautomatiseerd!",
                    "criteria": "Optellen tot 20 geautomatiseerd"
                })
        
        return eligible
    
    @staticmethod
    def award_diploma(
        db: Session,
        student_id: int,
        diploma_type: str
    ) -> Diploma:
        """Geef diploma aan student"""
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Check if already earned
        existing = db.query(Diploma).filter(
            Diploma.leerling_id == student_id,
            Diploma.diploma_type == diploma_type
        ).first()
        
        if existing:
            return existing
        
        # Create diploma
        diploma = Diploma(
            leerling_id=student_id,
            diploma_type=diploma_type,
            beschrijving=f"Diploma behaald voor {diploma_type}"
        )
        
        db.add(diploma)
        db.commit()
        db.refresh(diploma)
        
        return diploma
    
    @staticmethod
    def get_student_diplomas(
        db: Session,
        student_id: int
    ) -> List[Diploma]:
        """Haal alle diploma's van een student op"""
        return db.query(Diploma).filter(
            Diploma.leerling_id == student_id
        ).order_by(Diploma.behaald_op.desc()).all()
    
    @staticmethod
    def get_student_messages(
        db: Session,
        student_id: int,
        limit: int = 10
    ) -> List[TeacherMessage]:
        """Haal leerkracht berichten op voor student"""
        return db.query(TeacherMessage).filter(
            TeacherMessage.leerling_id == student_id
        ).order_by(TeacherMessage.aangemaakt_op.desc()).limit(limit).all()
    
    @staticmethod
    def mark_message_read(
        db: Session,
        student_id: int,
        message_id: int
    ) -> TeacherMessage:
        """Markeer bericht als gelezen"""
        message = db.query(TeacherMessage).filter(
            TeacherMessage.id == message_id,
            TeacherMessage.leerling_id == student_id
        ).first()
        
        if not message:
            raise ValueError(f"Message {message_id} not found for student {student_id}")
        
        message.is_gelezen = True
        message.gelezen_op = datetime.now()
        
        db.commit()
        db.refresh(message)
        
        return message
