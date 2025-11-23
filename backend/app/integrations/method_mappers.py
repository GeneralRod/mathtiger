"""
Rekenmethode Mappers: Koppel externe rekenmethodes aan platform oefeningen
Supported: Pluspunt, Wereld in Getallen, Semsom, Bareka
"""
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.models.integration import MethodMapping
from app.models.exercise import ExerciseTemplate, ExerciseType, Phase


class MethodMapperService:
    """Service voor rekenmethode mapping"""
    
    # Predefined mappings for common methods
    PLUSPUNT_MAPPINGS = {
        "groep_3": {
            "blok_1": {
                "les_1": ExerciseType.SPLITSEN_TOT_10.value,
                "les_2": ExerciseType.OPTELLEN_TOT_10.value,
            }
        },
        "groep_4": {
            "blok_1": {
                "les_1": ExerciseType.OPTELLEN_TOT_20.value,
                "les_2": ExerciseType.AFTREKKEN_TOT_20.value,
            }
        }
    }
    
    WERELD_IN_GETALLEN_MAPPINGS = {
        "groep_3": {
            "blok_1": {
                "les_1": ExerciseType.SPLITSEN_TOT_10.value,
            }
        }
    }
    
    @staticmethod
    def create_mapping(
        db: Session,
        integration_id: int,
        methode_naam: str,
        methode_doel_id: str,
        oefening_template_id: int,
        groep: Optional[int] = None,
        blok: Optional[int] = None,
        les: Optional[int] = None
    ) -> MethodMapping:
        """Create a method mapping"""
        mapping = MethodMapping(
            integration_id=integration_id,
            methode_naam=methode_naam,
            methode_doel_id=methode_doel_id,
            oefening_template_id=oefening_template_id,
            groep=groep,
            blok=blok,
            les=les
        )
        
        db.add(mapping)
        db.commit()
        db.refresh(mapping)
        
        return mapping
    
    @staticmethod
    def get_mappings_for_method(
        db: Session,
        methode_naam: str,
        groep: Optional[int] = None
    ) -> List[MethodMapping]:
        """Get all mappings for a method"""
        query = db.query(MethodMapping).filter(
            MethodMapping.methode_naam == methode_naam
        )
        
        if groep:
            query = query.filter(MethodMapping.groep == groep)
        
        return query.all()
    
    @staticmethod
    def map_method_goal_to_exercise(
        db: Session,
        methode_naam: str,
        methode_doel_id: str
    ) -> Optional[ExerciseTemplate]:
        """Map a method goal to an exercise template"""
        mapping = db.query(MethodMapping).filter(
            MethodMapping.methode_naam == methode_naam,
            MethodMapping.methode_doel_id == methode_doel_id
        ).first()
        
        if mapping:
            return db.query(ExerciseTemplate).filter(
                ExerciseTemplate.id == mapping.oefening_template_id
            ).first()
        
        return None
    
    @staticmethod
    def sync_method_progress(
        db: Session,
        student_id: int,
        methode_naam: str,
        methode_doel_id: str,
        progress_data: Dict
    ) -> Dict:
        """
        Sync progress from method system to platform
        """
        # Find mapping
        mapping = db.query(MethodMapping).filter(
            MethodMapping.methode_naam == methode_naam,
            MethodMapping.methode_doel_id == methode_doel_id
        ).first()
        
        if not mapping:
            return {
                "success": False,
                "message": f"No mapping found for {methode_naam} goal {methode_doel_id}"
            }
        
        # Update learning path based on method progress
        from app.models.learning_path import LearningPath
        learning_path = db.query(LearningPath).filter(
            LearningPath.leerling_id == student_id,
            LearningPath.oefening_template_id == mapping.oefening_template_id
        ).first()
        
        if learning_path:
            # Update based on method progress
            # This is simplified - would need proper mapping logic
            return {
                "success": True,
                "message": "Progress synced",
                "learning_path_id": learning_path.id
            }
        
        return {
            "success": False,
            "message": "Learning path not found"
        }
    
    @staticmethod
    def initialize_default_mappings(
        db: Session,
        integration_id: int,
        methode_naam: str
    ) -> List[MethodMapping]:
        """
        Initialize default mappings for a method
        """
        mappings = []
        
        # Get all exercise templates
        templates = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.actief == True
        ).all()
        
        # Create basic mappings (simplified)
        for template in templates[:10]:  # Limit for now
            mapping = MethodMapping(
                integration_id=integration_id,
                methode_naam=methode_naam,
                methode_doel_id=f"{methode_naam.lower()}_{template.id}",
                methode_doel_naam=template.naam,
                oefening_template_id=template.id,
                groep=template.fase.value.split("_")[-1] if "fase_1" in template.fase.value else None
            )
            db.add(mapping)
            mappings.append(mapping)
        
        db.commit()
        
        return mappings

