"""
2D Diagnostic Engine: Analyzes exercises based on speed (X-axis) and accuracy (Y-axis)
Based on cognitive theory: work memory overload, number sense, strategy use
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.exercise import ExerciseResult, DiagnosticState
from app.models.learning_path import LearningPath
from app.models.student import Student


class DiagnosticEngine:
    """Core diagnostic engine for 2D analysis (speed + accuracy)"""
    
    # Thresholds based on research
    AUTOMATISERING_SNELHEID_SECONDEN = 5.0  # < 5 seconds = fast
    AUTOMATISERING_JUSTHEID = 0.95  # 95%+ = accurate
    WERKGEHEUGEN_OVERBELASTING_FOUT_PERCENTAGE = 0.10  # > 10% errors = overload
    
    @staticmethod
    def calculate_diagnostic_state(
        gemiddelde_snelheid: float,
        gemiddelde_juistheid: float,
        aantal_pogingen: int = 0
    ) -> DiagnosticState:
        """
        Calculate 2D diagnostic state based on speed and accuracy
        
        States:
        - GROEN: Fast (<5s) AND accurate (95%+)
        - GEEL: Accurate (95%+) but slow (>5s)
        - BLAUW: Fast but inaccurate (>10% errors)
        - ORANJE: Slow AND inaccurate
        - PAARS: Too fast, many errors (work memory overload)
        - ROOD: Prerequisites missing
        """
        if aantal_pogingen == 0:
            return DiagnosticState.ROOD
        
        is_snel = gemiddelde_snelheid < DiagnosticEngine.AUTOMATISERING_SNELHEID_SECONDEN
        is_juist = gemiddelde_juistheid >= DiagnosticEngine.AUTOMATISERING_JUSTHEID
        is_zeer_snel = gemiddelde_snelheid < 3.0  # Very fast
        heeft_veel_fouten = gemiddelde_juistheid < (1.0 - DiagnosticEngine.WERKGEHEUGEN_OVERBELASTING_FOUT_PERCENTAGE)
        
        # PAARS: Very fast but many errors = work memory overload
        if is_zeer_snel and heeft_veel_fouten:
            return DiagnosticState.PAARS
        
        # GROEN: Fast and accurate = automated
        if is_snel and is_juist:
            return DiagnosticState.GROEN
        
        # GEEL: Accurate but slow = needs speed conditioning
        if is_juist and not is_snel:
            return DiagnosticState.GEEL
        
        # BLAUW: Fast but inaccurate = needs accuracy training
        if is_snel and not is_juist:
            return DiagnosticState.BLAUW
        
        # ORANJE: Slow and inaccurate = step back
        return DiagnosticState.ORANJE
    
    @staticmethod
    def analyze_error_pattern(
        resultaten: List[ExerciseResult],
        oefening_type: str
    ) -> Dict[str, any]:
        """
        Analyze error patterns to determine root cause
        
        Error types:
        - werkgeheugen: Too many items, transition errors
        - getalbegrip: Doesn't understand number relationships
        - strategie: Doesn't know the strategy
        - careless: Simple mistakes, typos
        - retention: Had it before but lost it
        """
        if not resultaten:
            return {"fout_type": "onbekend", "vertrouwensscore": 0.0}
        
        recente_resultaten = [r for r in resultaten if r.aangemaakt_op and 
                             (datetime.now() - r.aangemaakt_op).days < 30]
        
        if not recente_resultaten:
            recente_resultaten = resultaten[-10:]  # Last 10 if no recent
        
        totaal = len(recente_resultaten)
        fouten = [r for r in recente_resultaten if not r.is_correct]
        aantal_fouten = len(fouten)
        
        if aantal_fouten == 0:
            return {"fout_type": "geen_fouten", "vertrouwensscore": 1.0}
        
        fout_percentage = aantal_fouten / totaal
        
        # Analyze patterns
        gemiddelde_reactietijd = sum(r.reactietijd_seconden for r in recente_resultaten) / totaal
        gemiddelde_reactietijd_fouten = sum(r.reactietijd_seconden for r in fouten) / aantal_fouten if aantal_fouten > 0 else 0
        
        # Check for work memory overload
        # Pattern: Fast responses but many errors, especially when workload increases
        if gemiddelde_reactietijd < 4.0 and fout_percentage > 0.15:
            # Check if errors increase with session length
            if any(r.aantal_items_in_sessie and r.aantal_items_in_sessie > 5 for r in fouten):
                return {
                    "fout_type": "werkgeheugen",
                    "vertrouwensscore": 0.8,
                    "analyse": "Snelle reacties maar veel fouten, vooral bij langere sessies"
                }
        
        # Check for careless errors
        # Pattern: Very fast, random errors, no clear pattern
        if gemiddelde_reactietijd < 3.0 and fout_percentage < 0.20:
            # Check if answers are close to correct (typos)
            close_errors = 0
            for fout in fouten:
                if fout.oefening and fout.gegeven_antwoord:
                    correct = fout.oefening.correct_antwoord
                    verschil = abs(fout.gegeven_antwoord - correct)
                    if verschil <= 2:  # Close to correct
                        close_errors += 1
            
            if close_errors / aantal_fouten > 0.5:
                return {
                    "fout_type": "careless",
                    "vertrouwensscore": 0.7,
                    "analyse": "Snelle fouten, vaak dicht bij correct antwoord"
                }
        
        # Check for strategy errors
        # Pattern: Consistent errors, slow responses, systematic mistakes
        if gemiddelde_reactietijd > 6.0 and fout_percentage > 0.30:
            return {
                "fout_type": "strategie",
                "vertrouwensscore": 0.75,
                "analyse": "Traag en veel fouten, mogelijk strategie niet bekend"
            }
        
        # Check for number sense issues
        # Pattern: Errors in number relationships, especially with visual tasks
        if any("getalbegrip" in (r.fout_type or "") for r in fouten):
            return {
                "fout_type": "getalbegrip",
                "vertrouwensscore": 0.7,
                "analyse": "Problemen met getalbegrip en getalrelaties"
            }
        
        # Default: general difficulty
        return {
            "fout_type": "algemeen",
            "vertrouwensscore": 0.5,
            "analyse": f"{fout_percentage:.0%} fouten, gemiddeld {gemiddelde_reactietijd:.1f}s reactietijd"
        }
    
    @staticmethod
    def calculate_personal_target_time(
        student: Student,
        basis_doeltijd: float,
        historische_resultaten: List[ExerciseResult]
    ) -> float:
        """
        Calculate personalized target time based on:
        - Student's baseline speed
        - Learning speed factor
        - Historical performance
        - Special needs adjustments
        """
        # Start with base target time
        doeltijd = basis_doeltijd
        
        # Adjust for learning speed
        doeltijd = doeltijd / student.leersnelheid_factor
        
        # Adjust for baseline personal time
        if student.persoonlijke_doeltijd_basis:
            # Weighted average: 70% personal baseline, 30% exercise default
            doeltijd = 0.7 * student.persoonlijke_doeltijd_basis + 0.3 * doeltijd
        
        # Adjust for historical performance
        if historische_resultaten:
            recente = [r for r in historische_resultaten 
                      if r.aangemaakt_op and 
                      (datetime.now() - r.aangemaakt_op).days < 14]
            if recente:
                gemiddelde_snelheid = sum(r.reactietijd_seconden for r in recente) / len(recente)
                # If consistently faster, lower target; if slower, raise target
                doeltijd = 0.6 * doeltijd + 0.4 * gemiddelde_snelheid
        
        # Adjust for special needs
        if student.heeft_motorische_vertraging:
            doeltijd *= 1.5  # 50% more time
        
        if student.heeft_werkgeheugen_issues:
            doeltijd *= 1.3  # 30% more time
        
        # Ensure minimum and maximum bounds
        doeltijd = max(3.0, min(doeltijd, 15.0))
        
        return round(doeltijd, 1)
    
    @staticmethod
    def check_prerequisites(
        db: Session,
        leerling_id: int,
        vereiste_oefeningen: List[str]
    ) -> Tuple[bool, List[str]]:
        """
        Check if student has mastered prerequisite exercises
        
        Returns: (all_met, missing_list)
        """
        if not vereiste_oefeningen:
            return (True, [])
        
        missing = []
        
        for oefening_type in vereiste_oefeningen:
            # Find learning path for this exercise type
            from app.models.exercise import ExerciseTemplate
            template = db.query(ExerciseTemplate).filter(
                ExerciseTemplate.oefening_type == oefening_type
            ).first()
            
            if not template:
                continue
            
            leerpad = db.query(LearningPath).filter(
                LearningPath.leerling_id == leerling_id,
                LearningPath.oefening_template_id == template.id
            ).first()
            
            # Check if automated (GROEN state)
            if not leerpad or leerpad.huidige_status != DiagnosticState.GROEN:
                missing.append(oefening_type)
        
        return (len(missing) == 0, missing)

