"""
Administrative Systems Integration: Snappet, PowerSchool, Colt, etc.
"""
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.models.student import Student, Class
from app.models.integration import Integration, SyncLog


class AdminSystemService:
    """Service voor administratieve systemen integratie"""
    
    @staticmethod
    def sync_students_from_admin_system(
        db: Session,
        integration_id: int,
        students_data: List[Dict]
    ) -> Dict:
        """
        Sync students from admin system (Snappet, PowerSchool, etc.)
        """
        integration = db.query(Integration).filter(
            Integration.id == integration_id
        ).first()
        
        if not integration:
            raise ValueError(f"Integration {integration_id} not found")
        
        synced = []
        errors = []
        
        for student_data in students_data:
            try:
                # Find or create student
                student = db.query(Student).filter(
                    Student.naam == student_data.get("naam"),
                    Student.groep == student_data.get("groep", 0)
                ).first()
                
                if not student:
                    # Create new student
                    student = Student(
                        naam=student_data.get("naam"),
                        groep=student_data.get("groep", 0),
                        klas_id=integration.klas_id,
                        actief=True
                    )
                    db.add(student)
                    db.flush()
                
                # Update student data
                if "email" in student_data:
                    # Would update email if we had that field
                    pass
                
                synced.append({
                    "student_id": student.id,
                    "naam": student.naam
                })
            except Exception as e:
                errors.append({
                    "student_data": student_data,
                    "error": str(e)
                })
        
        db.commit()
        
        # Log sync
        sync_log = SyncLog(
            integration_id=integration_id,
            sync_type="students",
            status="success" if len(errors) == 0 else "partial",
            aantal_items=len(students_data),
            aantal_success=len(synced),
            aantal_errors=len(errors),
            error_details={"errors": errors} if errors else None
        )
        db.add(sync_log)
        db.commit()
        
        return {
            "integration_id": integration_id,
            "synced": synced,
            "errors": errors,
            "total": len(students_data),
            "success_count": len(synced)
        }
    
    @staticmethod
    def export_progress_to_admin_system(
        db: Session,
        integration_id: int,
        student_ids: Optional[List[int]] = None
    ) -> Dict:
        """
        Export student progress to admin system
        """
        integration = db.query(Integration).filter(
            Integration.id == integration_id
        ).first()
        
        if not integration:
            raise ValueError(f"Integration {integration_id} not found")
        
        # Get students
        if student_ids:
            students = db.query(Student).filter(
                Student.id.in_(student_ids)
            ).all()
        elif integration.klas_id:
            students = db.query(Student).filter(
                Student.klas_id == integration.klas_id
            ).all()
        else:
            students = []
        
        # Export progress data
        export_data = []
        for student in students:
            from app.models.learning_path import LearningPath
            learning_paths = db.query(LearningPath).filter(
                LearningPath.leerling_id == student.id
            ).all()
            
            automated_count = sum(1 for lp in learning_paths if lp.is_geautomatiseerd)
            
            export_data.append({
                "student_id": student.id,
                "naam": student.naam,
                "groep": student.groep,
                "geautomatiseerde_doelen": automated_count,
                "totaal_doelen": len(learning_paths)
            })
        
        # Log export
        sync_log = SyncLog(
            integration_id=integration_id,
            sync_type="progress",
            status="success",
            aantal_items=len(export_data),
            aantal_success=len(export_data)
        )
        db.add(sync_log)
        db.commit()
        
        return {
            "integration_id": integration_id,
            "exported": export_data,
            "total": len(export_data)
        }

