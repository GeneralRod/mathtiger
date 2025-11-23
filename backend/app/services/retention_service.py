"""
Retention Service: Spaced repetition protocol voor geautomatiseerde doelen
Voorkomt dat kinderen vaardigheden vergeten na automatisering
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseTemplate, DiagnosticState
from app.models.student import Student


class RetentionService:
    """Service voor retention tracking en maintenance scheduling"""
    
    # Spacing intervals (in days)
    SPACING_INTERVALS = [7, 14, 30, 60, 90, 180]  # Increasing intervals
    
    @staticmethod
    def get_maintenance_needed(
        db: Session,
        student_id: int
    ) -> List[Dict]:
        """
        Bepaal welke geautomatiseerde doelen onderhoud nodig hebben
        
        Returns list of templates that need maintenance
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        # Get all automated learning paths
        automated_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.is_geautomatiseerd == True
        ).all()
        
        maintenance_needed = []
        today = datetime.now()
        
        for path in automated_paths:
            if not path.automatiseerd_op:
                continue
            
            # Calculate days since automation
            days_since = (today - path.automatiseerd_op).days
            
            # Calculate when maintenance was last done
            last_maintenance = path.laatste_oefening_op
            days_since_maintenance = None
            
            if last_maintenance:
                days_since_maintenance = (today - last_maintenance).days
            else:
                # Never maintained, use automation date
                days_since_maintenance = days_since
            
            # Determine if maintenance is needed
            # Use spacing intervals: after 7 days, then 14, then 30, etc.
            needs_maintenance = RetentionService._should_maintain(
                days_since,
                days_since_maintenance,
                path.onderhouds_frequentie
            )
            
            if needs_maintenance:
                template = db.query(ExerciseTemplate).filter(
                    ExerciseTemplate.id == path.oefening_template_id
                ).first()
                
                if template:
                    maintenance_needed.append({
                        "template_id": template.id,
                        "template_naam": template.naam,
                        "oefening_type": template.oefening_type.value,
                        "dagen_sinds_automatisering": days_since,
                        "dagen_sinds_laatste_onderhoud": days_since_maintenance,
                        "onderhouds_frequentie": path.onderhouds_frequentie,
                        "prioriteit": RetentionService._calculate_priority(days_since_maintenance)
                    })
        
        # Sort by priority (highest first)
        maintenance_needed.sort(key=lambda x: x["prioriteit"], reverse=True)
        
        return maintenance_needed
    
    @staticmethod
    def _should_maintain(
        days_since_automation: int,
        days_since_maintenance: Optional[int],
        maintenance_frequency: int
    ) -> bool:
        """
        Determine if maintenance is needed based on spacing intervals
        """
        if days_since_maintenance is None:
            # Never maintained, check if it's been at least 7 days since automation
            return days_since_automation >= RetentionService.SPACING_INTERVALS[0]
        
        # Check if we've passed the next spacing interval
        frequency_index = min(maintenance_frequency, len(RetentionService.SPACING_INTERVALS) - 1)
        next_interval = RetentionService.SPACING_INTERVALS[frequency_index]
        
        return days_since_maintenance >= next_interval
    
    @staticmethod
    def _calculate_priority(days_since_maintenance: Optional[int]) -> int:
        """
        Calculate priority: higher = more urgent
        """
        if days_since_maintenance is None:
            return 100
        
        # More days = higher priority
        return min(100, days_since_maintenance * 2)
    
    @staticmethod
    def get_maintenance_session(
        db: Session,
        student_id: int,
        aantal_oefeningen: int = 5
    ) -> List[Dict]:
        """
        Genereer een onderhoudssessie met oefeningen van doelen die onderhoud nodig hebben
        """
        maintenance_needed = RetentionService.get_maintenance_needed(db, student_id)
        
        if not maintenance_needed:
            return []
        
        # Take top N templates that need maintenance
        selected = maintenance_needed[:aantal_oefeningen]
        
        session_exercises = []
        for item in selected:
            template = db.query(ExerciseTemplate).filter(
                ExerciseTemplate.id == item["template_id"]
            ).first()
            
            if template:
                session_exercises.append({
                    "template_id": template.id,
                    "template_naam": template.naam,
                    "oefening_type": template.oefening_type.value,
                    "reden": f"Onderhoud nodig ({item['dagen_sinds_laatste_onderhoud']} dagen geleden)",
                    "prioriteit": item["prioriteit"]
                })
        
        return session_exercises
    
    @staticmethod
    def update_retention(
        db: Session,
        student_id: int,
        template_id: int
    ) -> LearningPath:
        """
        Update retention tracking na een onderhoudssessie
        """
        path = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.oefening_template_id == template_id
        ).first()
        
        if not path:
            raise ValueError(f"Learning path not found for student {student_id}, template {template_id}")
        
        # Update maintenance tracking
        path.laatste_oefening_op = datetime.now()
        path.onderhouds_frequentie += 1
        
        db.commit()
        db.refresh(path)
        
        return path
    
    @staticmethod
    def get_retention_risk(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Bepaal retention risk: welke doelen lopen risico om vergeten te worden
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        automated_paths = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.is_geautomatiseerd == True
        ).all()
        
        high_risk = []
        medium_risk = []
        low_risk = []
        
        today = datetime.now()
        
        for path in automated_paths:
            if not path.automatiseerd_op:
                continue
            
            days_since_maintenance = None
            if path.laatste_oefening_op:
                days_since_maintenance = (today - path.laatste_oefening_op).days
            else:
                days_since_maintenance = (today - path.automatiseerd_op).days
            
            template = db.query(ExerciseTemplate).filter(
                ExerciseTemplate.id == path.oefening_template_id
            ).first()
            
            if not template:
                continue
            
            risk_item = {
                "template_id": template.id,
                "template_naam": template.naam,
                "dagen_sinds_laatste_onderhoud": days_since_maintenance
            }
            
            # Categorize risk
            if days_since_maintenance >= 90:
                high_risk.append(risk_item)
            elif days_since_maintenance >= 30:
                medium_risk.append(risk_item)
            else:
                low_risk.append(risk_item)
        
        return {
            "leerling_id": student_id,
            "high_risk": high_risk,
            "medium_risk": medium_risk,
            "low_risk": low_risk,
            "totaal_geautomatiseerd": len(automated_paths),
            "totaal_high_risk": len(high_risk)
        }
    
    @staticmethod
    def get_maintenance_schedule(
        db: Session,
        student_id: int
    ) -> Dict:
        """
        Genereer een onderhoudsschema voor de komende weken
        """
        maintenance_needed = RetentionService.get_maintenance_needed(db, student_id)
        retention_risk = RetentionService.get_retention_risk(db, student_id)
        
        # Group by priority and suggest schedule
        schedule = {
            "deze_week": [],
            "volgende_week": [],
            "deze_maand": []
        }
        
        for item in maintenance_needed:
            if item["prioriteit"] >= 80:
                schedule["deze_week"].append(item)
            elif item["prioriteit"] >= 50:
                schedule["volgende_week"].append(item)
            else:
                schedule["deze_maand"].append(item)
        
        return {
            "leerling_id": student_id,
            "schedule": schedule,
            "retention_risk": retention_risk,
            "aanbevolen_frequentie": "1x per week voor geautomatiseerde doelen"
        }
