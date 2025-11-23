"""
Parent Service: Ouder dashboard en communicatie
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.parent import Parent, ParentStudent, ParentNotification
from app.models.student import Student
from app.models.learning_path import LearningPath
from app.models.motivation import Diploma
from app.services.rekenmuur_service import RekenmuurService


class ParentService:
    """Service voor ouder functionaliteit"""
    
    @staticmethod
    def get_parent_dashboard(
        db: Session,
        parent_id: int
    ) -> Dict:
        """
        Haal ouder dashboard data op
        """
        parent = db.query(Parent).filter(Parent.id == parent_id).first()
        if not parent:
            raise ValueError(f"Parent {parent_id} not found")
        
        # Get all children
        parent_students = db.query(ParentStudent).filter(
            ParentStudent.ouder_id == parent_id,
            ParentStudent.kan_voortgang_zien == True
        ).all()
        
        kinderen = []
        for ps in parent_students:
            student = db.query(Student).filter(Student.id == ps.leerling_id).first()
            if not student:
                continue
            
            # Get rekenmuur progress
            try:
                rekenmuur = RekenmuurService.get_rekenmuur_for_student(db, student.id)
            except:
                rekenmuur = {
                    "totaal_geautomatiseerd": 0,
                    "totaal_blokken": 0,
                    "fase_progressie": {}
                }
            
            # Get recent diplomas
            recent_diplomas = db.query(Diploma).filter(
                Diploma.leerling_id == student.id
            ).order_by(Diploma.behaald_op.desc()).limit(3).all()
            
            # Get recent progress (last 7 days)
            week_ago = datetime.now() - timedelta(days=7)
            recent_paths = db.query(LearningPath).filter(
                LearningPath.leerling_id == student.id,
                LearningPath.bijgewerkt_op >= week_ago,
                LearningPath.is_geautomatiseerd == True
            ).count()
            
            kinderen.append({
                "leerling_id": student.id,
                "naam": student.naam,
                "groep": student.groep,
                "rekenmuur": {
                    "geautomatiseerd": rekenmuur["totaal_geautomatiseerd"],
                    "totaal": rekenmuur["totaal_blokken"],
                    "percentage": (rekenmuur["totaal_geautomatiseerd"] / rekenmuur["totaal_blokken"] * 100) if rekenmuur["totaal_blokken"] > 0 else 0
                },
                "recente_diplomas": [
                    {
                        "type": d.diploma_type,
                        "behaald_op": d.behaald_op.isoformat()
                    }
                    for d in recent_diplomas
                ],
                "recente_voortgang": recent_paths
            })
        
        # Get unread notifications
        unread_notifications = db.query(ParentNotification).filter(
            ParentNotification.ouder_id == parent_id,
            ParentNotification.is_gelezen == False
        ).count()
        
        return {
            "ouder_id": parent_id,
            "ouder_naam": parent.naam,
            "kinderen": kinderen,
            "ongelezen_notificaties": unread_notifications
        }
    
    @staticmethod
    def get_child_progress(
        db: Session,
        parent_id: int,
        child_id: int
    ) -> Dict:
        """
        Haal gedetailleerde voortgang op voor een specifiek kind
        """
        # Verify parent has access
        parent_student = db.query(ParentStudent).filter(
            ParentStudent.ouder_id == parent_id,
            ParentStudent.leerling_id == child_id,
            ParentStudent.kan_voortgang_zien == True
        ).first()
        
        if not parent_student:
            raise ValueError("Parent does not have access to this child")
        
        student = db.query(Student).filter(Student.id == child_id).first()
        if not student:
            raise ValueError(f"Child {child_id} not found")
        
        # Get full rekenmuur
        try:
            rekenmuur = RekenmuurService.get_rekenmuur_for_student(db, child_id)
        except:
            rekenmuur = {
                "blokken": [],
                "fase_progressie": {}
            }
        
        # Get all diplomas
        diplomas = db.query(Diploma).filter(
            Diploma.leerling_id == child_id
        ).order_by(Diploma.behaald_op.desc()).all()
        
        # Get learning paths summary
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == child_id
        ).all()
        
        automated_count = sum(1 for lp in learning_paths if lp.is_geautomatiseerd)
        in_progress_count = sum(1 for lp in learning_paths if lp.huidige_status.value != "rood" and not lp.is_geautomatiseerd)
        
        return {
            "leerling_id": child_id,
            "leerling_naam": student.naam,
            "groep": student.groep,
            "rekenmuur": rekenmuur,
            "diplomas": [
                {
                    "id": d.id,
                    "type": d.diploma_type,
                    "behaald_op": d.behaald_op.isoformat(),
                    "beschrijving": d.beschrijving
                }
                for d in diplomas
            ],
            "samenvatting": {
                "geautomatiseerd": automated_count,
                "in_progress": in_progress_count,
                "totaal": len(learning_paths)
            }
        }
    
    @staticmethod
    def get_tips_for_home(
        db: Session,
        child_id: int
    ) -> List[Dict]:
        """
        Genereer tips voor thuis oefenen
        """
        student = db.query(Student).filter(Student.id == child_id).first()
        if not student:
            raise ValueError(f"Child {child_id} not found")
        
        # Get learning paths that need work
        learning_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == child_id,
            LearningPath.is_geautomatiseerd == False
        ).limit(5).all()
        
        tips = []
        
        for lp in learning_paths:
            template = lp.oefening_template
            if not template:
                continue
            
            # Generate tip based on exercise type
            if "tafel" in template.oefening_type.value:
                tips.append({
                    "type": "tafels",
                    "titel": f"Oefen de tafel van {template.oefening_type.value.split('_')[-1]}",
                    "tip": f"Maak samen een tafelspelletje! Vraag regelmatig: 'Wat is 3 x {template.oefening_type.value.split('_')[-1]}?'",
                    "oefening_type": template.oefening_type.value
                })
            elif "optellen" in template.oefening_type.value:
                tips.append({
                    "type": "optellen",
                    "titel": "Oefen optellen",
                    "tip": "Gebruik alledaagse situaties: 'Je hebt 5 appels, ik geef er 3 bij. Hoeveel heb je nu?'",
                    "oefening_type": template.oefening_type.value
                })
            elif "aftrekken" in template.oefening_type.value:
                tips.append({
                    "type": "aftrekken",
                    "titel": "Oefen aftrekken",
                    "tip": "Gebruik concrete voorbeelden: 'Je had 10 snoepjes, je eet er 4 op. Hoeveel blijven er over?'",
                    "oefening_type": template.oefening_type.value
                })
        
        # Add general tips
        if len(tips) < 3:
            tips.append({
                "type": "algemeen",
                "titel": "Dagelijks oefenen",
                "tip": "5-10 minuten per dag oefenen is effectiever dan één keer per week lang oefenen."
            })
            tips.append({
                "type": "algemeen",
                "titel": "Positieve feedback",
                "tip": "Geef complimenten voor inspanning, niet alleen voor het juiste antwoord."
            })
        
        return tips[:5]  # Max 5 tips
    
    @staticmethod
    def submit_feedback(
        db: Session,
        parent_id: int,
        child_id: int,
        feedback: str,
        feedback_type: str = "algemeen"
    ) -> Dict:
        """
        Ouder kan feedback geven
        """
        # Verify parent has access
        parent_student = db.query(ParentStudent).filter(
            ParentStudent.ouder_id == parent_id,
            ParentStudent.leerling_id == child_id
        ).first()
        
        if not parent_student:
            raise ValueError("Parent does not have access to this child")
        
        # Create notification for teacher (simplified - would need TeacherMessage or separate feedback table)
        # For now, just return success
        return {
            "message": "Feedback ontvangen",
            "ouder_id": parent_id,
            "leerling_id": child_id,
            "feedback_type": feedback_type
        }
    
    @staticmethod
    def get_notifications(
        db: Session,
        parent_id: int,
        limit: int = 20
    ) -> List[ParentNotification]:
        """Haal notificaties op voor ouder"""
        return db.query(ParentNotification).filter(
            ParentNotification.ouder_id == parent_id
        ).order_by(ParentNotification.aangemaakt_op.desc()).limit(limit).all()
    
    @staticmethod
    def mark_notification_read(
        db: Session,
        parent_id: int,
        notification_id: int
    ) -> ParentNotification:
        """Markeer notificatie als gelezen"""
        notification = db.query(ParentNotification).filter(
            ParentNotification.id == notification_id,
            ParentNotification.ouder_id == parent_id
        ).first()
        
        if not notification:
            raise ValueError(f"Notification {notification_id} not found")
        
        notification.is_gelezen = True
        notification.gelezen_op = datetime.now()
        
        db.commit()
        db.refresh(notification)
        
        return notification

