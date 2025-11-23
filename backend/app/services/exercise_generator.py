"""
Exercise Generator: Creates adaptive exercises based on learning path and diagnostic state
"""
import random
import uuid
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.exercise import ExerciseTemplate, Exercise, ExerciseType
from app.models.learning_path import LearningPath
from app.models.student import Student
from app.services.diagnostic_engine import DiagnosticEngine


class ExerciseGenerator:
    """Generates exercises based on student's learning path and diagnostic state"""
    
    @staticmethod
    def generate_exercise(
        template: ExerciseTemplate,
        leerling: Student
    ) -> Tuple[str, float, List[float]]:
        """
        Generate a single exercise based on template
        
        Returns: (question, correct_answer, distractor_answers)
        """
        oefening_type = template.oefening_type
        min_val = template.min_waarde
        max_val = template.max_waarde
        
        # Generate based on exercise type
        if "splitsen" in oefening_type.value:
            return ExerciseGenerator._generate_splitsen(min_val, max_val)
        elif "optellen" in oefening_type.value:
            return ExerciseGenerator._generate_optellen(min_val, max_val)
        elif "aftrekken" in oefening_type.value:
            return ExerciseGenerator._generate_aftrekken(min_val, max_val)
        elif "tafel" in oefening_type.value:
            return ExerciseGenerator._generate_tafel(oefening_type.value)
        elif "deeltafel" in oefening_type.value:
            return ExerciseGenerator._generate_deeltafel(oefening_type.value)
        else:
            # Default: simple addition
            a = random.randint(min_val, max_val)
            b = random.randint(min_val, max_val)
            return (f"{a} + {b} = ?", float(a + b), ExerciseGenerator._generate_distractors(a + b))
    
    @staticmethod
    def _generate_splitsen(min_val: int, max_val: int) -> Tuple[str, float, List[float]]:
        """Generate splitting exercise: e.g., 7 = ? + ?"""
        totaal = random.randint(min_val, max_val)
        deel1 = random.randint(1, totaal - 1)
        deel2 = totaal - deel1
        vraag = f"{totaal} = ? + ?"
        return (vraag, float(deel1), ExerciseGenerator._generate_distractors(deel1, totaal))
    
    @staticmethod
    def _generate_optellen(min_val: int, max_val: int) -> Tuple[str, float, List[float]]:
        """Generate addition exercise"""
        a = random.randint(min_val, max_val)
        b = random.randint(min_val, max_val)
        # Ensure result doesn't exceed reasonable bounds
        if a + b > max_val * 2:
            b = max_val * 2 - a
        return (f"{a} + {b} = ?", float(a + b), ExerciseGenerator._generate_distractors(a + b))
    
    @staticmethod
    def _generate_aftrekken(min_val: int, max_val: int) -> Tuple[str, float, List[float]]:
        """Generate subtraction exercise"""
        result = random.randint(min_val, max_val)
        b = random.randint(1, result)
        a = result + b
        return (f"{a} - {b} = ?", float(result), ExerciseGenerator._generate_distractors(result, a))
    
    @staticmethod
    def _generate_tafel(tafel_type: str) -> Tuple[str, float, List[float]]:
        """Generate multiplication table exercise"""
        # Extract table number from type (e.g., "tafel_7" -> 7)
        tafel_nummer = int(tafel_type.split("_")[-1])
        multiplier = random.randint(1, 10)
        result = tafel_nummer * multiplier
        return (f"{tafel_nummer} × {multiplier} = ?", float(result), 
                ExerciseGenerator._generate_distractors(result))
    
    @staticmethod
    def _generate_deeltafel(deeltafel_type: str) -> Tuple[str, float, List[float]]:
        """Generate division exercise"""
        deeltafel_nummer = int(deeltafel_type.split("_")[-1])
        quotient = random.randint(1, 10)
        dividend = deeltafel_nummer * quotient
        return (f"{dividend} : {deeltafel_nummer} = ?", float(quotient),
                ExerciseGenerator._generate_distractors(quotient))
    
    @staticmethod
    def _generate_distractors(correct: float, max_val: Optional[int] = None) -> List[float]:
        """Generate distractor answers (wrong but plausible)"""
        distractors = []
        
        # Common error patterns
        # 1. Off by 1
        if correct > 0:
            distractors.append(correct - 1)
        distractors.append(correct + 1)
        
        # 2. Off by 10 (for larger numbers)
        if correct >= 10:
            distractors.append(correct - 10)
            distractors.append(correct + 10)
        
        # 3. Reversed digits (e.g., 23 -> 32)
        if 10 <= correct < 100:
            digits = str(int(correct))
            if len(digits) == 2:
                reversed_num = float(digits[1] + digits[0])
                if reversed_num != correct:
                    distractors.append(reversed_num)
        
        # 4. Random nearby numbers
        for _ in range(2):
            offset = random.randint(-5, 5)
            distractor = correct + offset
            if distractor > 0 and distractor != correct:
                distractors.append(distractor)
        
        # Remove duplicates and limit
        distractors = list(set([d for d in distractors if d > 0 and d != correct]))[:4]
        
        return distractors[:4]  # Max 4 distractors
    
    @staticmethod
    def generate_session(
        db: Session,
        leerling_id: int,
        oefening_type: Optional[ExerciseType] = None,
        aantal_oefeningen: int = 10,
        sessie_lengte_minuten: Optional[int] = None
    ) -> List[Exercise]:
        """
        Generate a complete exercise session for a student
        
        If oefening_type is None, selects based on learning path
        """
        leerling = db.query(Student).filter(Student.id == leerling_id).first()
        if not leerling:
            raise ValueError(f"Student {leerling_id} not found")
        
        sessie_id = str(uuid.uuid4())
        oefeningen = []
        
        # Determine exercise type if not provided
        if oefening_type is None:
            oefening_type = ExerciseGenerator._select_next_exercise_type(db, leerling_id)
        
        # Find template
        template = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.oefening_type == oefening_type,
            ExerciseTemplate.actief == True
        ).first()
        
        if not template:
            raise ValueError(f"Exercise template for {oefening_type} not found")
        
        # Adjust number of exercises based on student needs
        if leerling.heeft_werkgeheugen_issues:
            aantal_oefeningen = min(aantal_oefeningen, 8)  # Shorter sessions
        
        # Generate exercises
        for i in range(aantal_oefeningen):
            vraag, correct_antwoord, distractors = ExerciseGenerator.generate_exercise(template, leerling)
            
            # Create visual support if needed
            visuele_ondersteuning = None
            if template.ondersteuning_visueel and leerling.heeft_taalbarriere:
                visuele_ondersteuning = {
                    "type": "blokjes",
                    "aantal": int(correct_antwoord) if correct_antwoord.is_integer() else None
                }
            
            oefening = Exercise(
                template_id=template.id,
                leerling_id=leerling_id,
                vraag=vraag,
                correct_antwoord=correct_antwoord,
                alternatieve_antwoorden=distractors,
                visuele_ondersteuning=visuele_ondersteuning,
                sessie_id=sessie_id,
                volgorde_in_sessie=i + 1
            )
            
            db.add(oefening)
            oefeningen.append(oefening)
        
        db.commit()
        
        # Refresh to get IDs
        for oefening in oefeningen:
            db.refresh(oefening)
        
        return oefeningen
    
    @staticmethod
    def _select_next_exercise_type(db: Session, leerling_id: int) -> ExerciseType:
        """
        Select next exercise type based on learning path
        KRITIEK: Blokkeert vooruitgang als prerequisites niet geautomatiseerd zijn
        
        Prioritizes exercises that are:
        1. Not yet automated (not GROEN)
        2. Have prerequisites met (GEBLOKKEERD als niet geautomatiseerd)
        3. Match student's current phase
        """
        # Get student's current phase (based on groep)
        leerling = db.query(Student).filter(Student.id == leerling_id).first()
        if not leerling:
            return ExerciseType.SPLITSEN_TOT_10  # Default
        
        # Map groep to phase
        from app.models.exercise import Phase
        if leerling.groep <= 3:
            fase = Phase.FASE_1A
        elif leerling.groep == 4:
            fase = Phase.FASE_1B
        elif leerling.groep == 5:
            fase = Phase.FASE_2
        else:
            fase = Phase.FASE_3
        
        # Find templates in this phase
        templates = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.fase == fase,
            ExerciseTemplate.actief == True
        ).order_by(ExerciseTemplate.volgorde).all()
        
        # Check learning paths - KRITIEK: Blokkeer als prerequisites niet geautomatiseerd
        for template in templates:
            leerpad = db.query(LearningPath).filter(
                LearningPath.leerling_id == leerling_id,
                LearningPath.oefening_template_id == template.id
            ).first()
            
            # KRITIEK: Check prerequisites FIRST - blokkeer als niet geautomatiseerd
            from app.services.diagnostic_engine import DiagnosticEngine
            from app.models.exercise import DiagnosticState
            
            # Convert vereiste_oefeningen (list of exercise_type strings) to check
            vereiste_types = template.vereiste_oefeningen or []
            if vereiste_types:
                # Check if all prerequisites are automated (GROEN)
                alle_geautomatiseerd = True
                ontbrekende = []
                
                for vereiste_type_str in vereiste_types:
                    # Find template for prerequisite
                    vereiste_template = db.query(ExerciseTemplate).filter(
                        ExerciseTemplate.oefening_type == ExerciseType(vereiste_type_str),
                        ExerciseTemplate.actief == True
                    ).first()
                    
                    if not vereiste_template:
                        continue
                    
                    # Check if student has automated this prerequisite
                    vereiste_leerpad = db.query(LearningPath).filter(
                        LearningPath.leerling_id == leerling_id,
                        LearningPath.oefening_template_id == vereiste_template.id
                    ).first()
                    
                    # Prerequisite must be GROEN (automated) to proceed
                    if not vereiste_leerpad or vereiste_leerpad.huidige_status != DiagnosticState.GROEN:
                        alle_geautomatiseerd = False
                        ontbrekende.append(vereiste_template.naam)
                
                # BLOKKEER: Als prerequisites niet geautomatiseerd zijn, skip deze template
                if not alle_geautomatiseerd:
                    continue  # Skip this template, try next one
            
            # If no learning path exists, create one (first time)
            if not leerpad:
                return template.oefening_type
            
            # If learning path exists and not automated, use it
            if leerpad and leerpad.huidige_status != DiagnosticState.GROEN:
                return template.oefening_type
        
        # If all exercises in phase are automated, check if we can move to next phase
        # For now, return the first exercise in current phase (repetition/retention)
        if templates:
            return templates[0].oefening_type
        
        return ExerciseType.SPLITSEN_TOT_10

