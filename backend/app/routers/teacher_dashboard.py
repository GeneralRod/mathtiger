from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta
from app.database import get_db
from app.models.student import Student, Class
from app.models.learning_path import LearningPath
from app.models.exercise import ExerciseResult, DiagnosticState, ExerciseTemplate
from app.models.intervention import Intervention, InterventionType, InterventionStatus
from app.services.diagnostic_engine import DiagnosticEngine

router = APIRouter()


@router.get("/teacher/class/{class_id}/help-needed")
def get_students_needing_help(class_id: int, db: Session = Depends(get_db)):
    """
    View 1: Who Needs Help Today?
    Returns actionable list of students who need immediate attention
    """
    klas = db.query(Class).filter(Class.id == class_id).first()
    if not klas:
        raise HTTPException(status_code=404, detail="Class not found")
    
    leerlingen = db.query(Student).filter(
        Student.klas_id == class_id,
        Student.actief == True
    ).all()
    
    help_needed = []
    
    for leerling in leerlingen:
        # Get recent learning paths
        recente_leerpaden = db.query(LearningPath).filter(
            LearningPath.leerling_id == leerling.id,
            LearningPath.laatste_oefening_op >= datetime.now() - timedelta(days=7)
        ).all()
        
        if not recente_leerpaden:
            continue
        
        # Find problematic states
        from app.models.exercise import ExerciseTemplate
        for leerpad in recente_leerpaden:
            status = leerpad.huidige_status
            template = db.query(ExerciseTemplate).filter(ExerciseTemplate.id == leerpad.oefening_template_id).first()
            template_naam = template.naam if template else "onbekend"
            
            if status == DiagnosticState.PAARS:
                help_needed.append({
                    "leerling_id": leerling.id,
                    "leerling_naam": leerling.naam,
                    "probleem": "Werkgeheugen-overbelast",
                    "details": f"Gaat te snel, maakt veel fouten bij {template_naam}",
                    "prioriteit": "hoog",
                    "suggestie": "Sessie-lengte verkorten tot 5 minuten, focus op juistheid eerst"
                })
            elif status == DiagnosticState.ORANJE:
                help_needed.append({
                    "leerling_id": leerling.id,
                    "leerling_naam": leerling.naam,
                    "probleem": "Traag en onnauwurig",
                    "details": f"Zowel traag als onnauwkeurig bij {template_naam}",
                    "prioriteit": "hoog",
                    "suggestie": "Stap terug naar vorige niveau, voorkennis versterken"
                })
            elif status == DiagnosticState.BLAUW:
                help_needed.append({
                    "leerling_id": leerling.id,
                    "leerling_naam": leerling.naam,
                    "probleem": "Slordig door snelheidsdrift",
                    "details": f"Snel maar onnauwkeurig bij {template_naam}",
                    "prioriteit": "medium",
                    "suggestie": "Snelheid terugnemen, focus op zorgvuldigheid"
                })
            elif status == DiagnosticState.GEEL:
                help_needed.append({
                    "leerling_id": leerling.id,
                    "leerling_naam": leerling.naam,
                    "probleem": "Traag maar juist",
                    "details": f"Juist maar te langzaam bij {template_naam}",
                    "prioriteit": "laag",
                    "suggestie": "Meer snelheidsconditionering nodig"
                })
    
    return {"leerlingen": help_needed, "totaal": len(help_needed)}


@router.get("/teacher/class/{class_id}/progress-status")
def get_class_progress_status(class_id: int, db: Session = Depends(get_db)):
    """
    View 2: Who is On Track?
    Groups students by progress status
    """
    klas = db.query(Class).filter(Class.id == class_id).first()
    if not klas:
        raise HTTPException(status_code=404, detail="Class not found")
    
    leerlingen = db.query(Student).filter(
        Student.klas_id == class_id,
        Student.actief == True
    ).all()
    
    goed_op_weg = []
    iets_achter = []
    aanzienlijk_achter = []
    
    for leerling in leerlingen:
        # Get all learning paths
        leerpaden = db.query(LearningPath).filter(
            LearningPath.leerling_id == leerling.id
        ).all()
        
        if not leerpaden:
            iets_achter.append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "reden": "Nog geen oefeningen gedaan"
            })
            continue
        
        # Count automated vs in progress
        geautomatiseerd = sum(1 for lp in leerpaden if lp.is_geautomatiseerd)
        in_progress = sum(1 for lp in leerpaden if lp.huidige_status != DiagnosticState.GROEN and lp.huidige_status != DiagnosticState.ROOD)
        totaal = len(leerpaden)
        
        automatiseer_percentage = geautomatiseerd / totaal if totaal > 0 else 0.0
        
        if automatiseer_percentage >= 0.7:  # 70%+ automated
            goed_op_weg.append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "geautomatiseerd": geautomatiseerd,
                "totaal": totaal,
                "percentage": automatiseer_percentage
            })
        elif automatiseer_percentage >= 0.4:  # 40-70%
            iets_achter.append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "geautomatiseerd": geautomatiseerd,
                "totaal": totaal,
                "percentage": automatiseer_percentage
            })
        else:  # < 40%
            aanzienlijk_achter.append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "geautomatiseerd": geautomatiseerd,
                "totaal": totaal,
                "percentage": automatiseer_percentage
            })
    
    return {
        "goed_op_weg": {"aantal": len(goed_op_weg), "leerlingen": goed_op_weg},
        "iets_achter": {"aantal": len(iets_achter), "leerlingen": iets_achter},
        "aanzienlijk_achter": {"aantal": len(aanzienlijk_achter), "leerlingen": aanzienlijk_achter}
    }


@router.get("/teacher/class/{class_id}/week-progress")
def get_week_progress(class_id: int, db: Session = Depends(get_db)):
    """
    View 3: Progress This Week
    Shows group average, spread, and distribution
    """
    klas = db.query(Class).filter(Class.id == class_id).first()
    if not klas:
        raise HTTPException(status_code=404, detail="Class not found")
    
    leerlingen = db.query(Student).filter(
        Student.klas_id == class_id,
        Student.actief == True
    ).all()
    
    # Get all results from this week
    week_start = datetime.now() - timedelta(days=7)
    resultaten = db.query(ExerciseResult).join(Student).filter(
        Student.klas_id == class_id,
        ExerciseResult.aangemaakt_op >= week_start
    ).all()
    
    if not resultaten:
        return {
            "groepsgemiddelde_snelheid": 0.0,
            "groepsgemiddelde_juistheid": 0.0,
            "spreiding": 0.0,
            "verdeling": {}
        }
    
    # Calculate averages
    gemiddelde_snelheid = sum(r.reactietijd_seconden for r in resultaten) / len(resultaten)
    gemiddelde_juistheid = sum(1 for r in resultaten if r.is_correct) / len(resultaten)
    
    # Calculate spread (standard deviation)
    snelheden = [r.reactietijd_seconden for r in resultaten]
    if len(snelheden) > 1:
        mean = sum(snelheden) / len(snelheden)
        variance = sum((x - mean) ** 2 for x in snelheden) / len(snelheden)
        spreiding = variance ** 0.5
    else:
        spreiding = 0.0
    
    # Distribution by diagnostic state
    verdeling = {}
    for state in DiagnosticState:
        count = sum(1 for r in resultaten if r.diagnostische_status == state)
        if count > 0:
            verdeling[state.value] = count
    
    return {
        "groepsgemiddelde_snelheid": round(gemiddelde_snelheid, 2),
        "groepsgemiddelde_juistheid": round(gemiddelde_juistheid, 2),
        "spreiding": round(spreiding, 2),
        "verdeling": verdeling,
        "totaal_oefeningen": len(resultaten)
    }


@router.get("/teacher/class/{class_id}/long-term-trends")
def get_long_term_trends(class_id: int, db: Session = Depends(get_db)):
    """
    View 4: Long-term Trends (This Year) - Rekenstapel Visualisatie
    Shows rekenmuur progression over time with monthly snapshots
    """
    klas = db.query(Class).filter(Class.id == class_id).first()
    if not klas:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Get all learning paths for students in this class
    leerlingen = db.query(Student).filter(
        Student.klas_id == class_id,
        Student.actief == True
    ).all()
    
    leerling_ids = [l.id for l in leerlingen]
    
    # Get all learning paths
    leerpaden = db.query(LearningPath).filter(
        LearningPath.leerling_id.in_(leerling_ids)
    ).all()
    
    # Get all exercise results to track monthly progress
    resultaten = db.query(ExerciseResult).filter(
        ExerciseResult.leerling_id.in_(leerling_ids),
        ExerciseResult.aangemaakt_op >= datetime.now() - timedelta(days=365)  # Last year
    ).all()
    
    # Group by exercise template and phase
    templates = db.query(ExerciseTemplate).order_by(
        ExerciseTemplate.fase, ExerciseTemplate.volgorde
    ).all()
    
    # Create monthly snapshots (simplified: use current data grouped by month)
    from collections import defaultdict
    monthly_data = defaultdict(lambda: defaultdict(int))  # month -> template_id -> automated_count
    
    # For each template, calculate monthly progress
    trends = []
    for template in templates:
        template_leerpaden = [lp for lp in leerpaden if lp.oefening_template_id == template.id]
        
        if not template_leerpaden:
            continue
        
        # Get results for this template
        template_resultaten = [
            r for r in resultaten 
            if r.oefening and r.oefening.template_id == template.id
        ]
        
        # Calculate current state
        geautomatiseerd_nu = sum(1 for lp in template_leerpaden if lp.is_geautomatiseerd)
        totaal = len(template_leerpaden)
        percentage_nu = geautomatiseerd_nu / totaal if totaal > 0 else 0.0
        
        # Estimate monthly progress (simplified: distribute based on when students started)
        monthly_snapshots = []
        if template_resultaten:
            # Group results by month
            monthly_counts = defaultdict(lambda: {"total": 0, "correct": 0})
            
            for r in template_resultaten:
                if r.aangemaakt_op:
                    month_key = r.aangemaakt_op.strftime("%Y-%m")
                    monthly_counts[month_key]["total"] += 1
                    if r.is_correct:
                        monthly_counts[month_key]["correct"] += 1
            
            # Convert to percentage progression
            cumulative_automated = 0
            for month in sorted(monthly_counts.keys()):
                month_data = monthly_counts[month]
                # Estimate: if 80%+ correct in a month, consider it progress
                if month_data["total"] > 0:
                    accuracy = month_data["correct"] / month_data["total"]
                    if accuracy >= 0.8:
                        cumulative_automated += (totaal * 0.1)  # Rough estimate
                    monthly_snapshots.append({
                        "maand": month,
                        "percentage": min(100, round((cumulative_automated / totaal) * 100, 1)) if totaal > 0 else 0
                    })
        
        # If no monthly data, create simple progression
        if not monthly_snapshots:
            # Estimate based on current percentage
            if percentage_nu > 0:
                monthly_snapshots = [
                    {"maand": "2024-09", "percentage": 0},
                    {"maand": "2024-10", "percentage": round(percentage_nu * 0.3 * 100, 1)},
                    {"maand": "2024-12", "percentage": round(percentage_nu * 0.6 * 100, 1)},
                    {"maand": "2025-03", "percentage": round(percentage_nu * 0.8 * 100, 1)},
                    {"maand": "2025-06", "percentage": round(percentage_nu * 100, 1)}
                ]
        
        trends.append({
            "oefening": template.naam,
            "fase": template.fase.value,
            "geautomatiseerd_nu": geautomatiseerd_nu,
            "totaal": totaal,
            "percentage_nu": round(percentage_nu * 100, 1),
            "maandelijkse_voortgang": monthly_snapshots
        })
    
    # Group by phase for rekenstapel visualization
    from app.models.exercise import Phase
    fase_groepen = {
        "fase_1a": [],
        "fase_1b": [],
        "fase_2": [],
        "fase_3": []
    }
    
    for trend in trends:
        fase = trend["fase"]
        if fase in fase_groepen:
            fase_groepen[fase].append(trend)
    
    return {
        "trends": trends,
        "fase_groepen": fase_groepen,
        "samenvatting": {
            "totaal_leerlingen": len(leerlingen),
            "totaal_oefeningen": len(trends),
            "gemiddelde_voortgang": round(
                sum(t["percentage_nu"] for t in trends) / len(trends) if trends else 0, 1
            )
        }
    }


@router.get("/teacher/class/{class_id}/differentiation-groups")
def generate_differentiation_groups(class_id: int, db: Session = Depends(get_db)):
    """
    KRITIEK: Automatische groepsdifferentiatie-generator
    Groepeert leerlingen op basis van diagnostische statussen en voortgang
    """
    klas = db.query(Class).filter(Class.id == class_id).first()
    if not klas:
        raise HTTPException(status_code=404, detail="Class not found")
    
    leerlingen = db.query(Student).filter(
        Student.klas_id == class_id,
        Student.actief == True
    ).all()
    
    # Get all learning paths for these students
    leerling_ids = [l.id for l in leerlingen]
    leerpaden = db.query(LearningPath).filter(
        LearningPath.leerling_id.in_(leerling_ids)
    ).all()
    
    # Group students by diagnostic state and current exercise
    groups = {
        "groep_a": [],  # Sterke automatiseerders (GROEN, kunnen uitdagender stof)
        "groep_b": [],  # On-schema (GEEL, normaal tempo)
        "groep_c": [],  # Langzamer (ORANJE, meer herhaling nodig)
        "groep_d": []   # Zeer achter (ROOD/PAARS, intensieve support)
    }
    
    for leerling in leerlingen:
        leerling_leerpaden = [lp for lp in leerpaden if lp.leerling_id == leerling.id]
        
        if not leerling_leerpaden:
            # No data yet - put in groep B (default)
            groups["groep_b"].append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "reden": "Nog geen data beschikbaar"
            })
            continue
        
        # Find most recent learning path
        recent_leerpad = max(leerling_leerpaden, key=lambda lp: lp.laatste_oefening_op or datetime.min)
        
        # Get template info
        template = db.query(ExerciseTemplate).filter(
            ExerciseTemplate.id == recent_leerpad.oefening_template_id
        ).first()
        
        status = recent_leerpad.huidige_status
        voortgang = recent_leerpad.voortgang_percentage or 0.0
        
        # Categorize based on status and progress
        if status == DiagnosticState.GROEN and voortgang >= 0.8:
            # Sterke automatiseerder - kan uitdagender stof
            groups["groep_a"].append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "huidige_oefening": template.naam if template else "onbekend",
                "status": status.value,
                "voortgang": round(voortgang * 100, 1),
                "suggestie": "Uitdagender stof (hogere tafels, deeltafels)"
            })
        elif status in [DiagnosticState.GEEL, DiagnosticState.BLAUW] or (status == DiagnosticState.GROEN and voortgang < 0.8):
            # On-schema - normaal tempo
            groups["groep_b"].append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "huidige_oefening": template.naam if template else "onbekend",
                "status": status.value,
                "voortgang": round(voortgang * 100, 1),
                "suggestie": "Normaal tempo, huidige stof verder oefenen"
            })
        elif status == DiagnosticState.ORANJE:
            # Langzamer - meer herhaling
            groups["groep_c"].append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "huidige_oefening": template.naam if template else "onbekend",
                "status": status.value,
                "voortgang": round(voortgang * 100, 1),
                "suggestie": "Meer herhaling, stap terug naar vorige niveau"
            })
        else:  # ROOD of PAARS
            # Zeer achter - intensieve support
            groups["groep_d"].append({
                "leerling_id": leerling.id,
                "leerling_naam": leerling.naam,
                "huidige_oefening": template.naam if template else "onbekend",
                "status": status.value,
                "voortgang": round(voortgang * 100, 1),
                "suggestie": "Intensieve 1-op-1 support nodig, voorkennis versterken"
            })
    
    return {
        "groep_a": {
            "naam": "Sterke Automatiseerders",
            "aantal": len(groups["groep_a"]),
            "leerlingen": groups["groep_a"],
            "doel": "Uitdagender stof (hogere tafels, deeltafels)"
        },
        "groep_b": {
            "naam": "On-Schema",
            "aantal": len(groups["groep_b"]),
            "leerlingen": groups["groep_b"],
            "doel": "Normaal tempo, huidige stof verder oefenen"
        },
        "groep_c": {
            "naam": "Meer Herhaling Nodig",
            "aantal": len(groups["groep_c"]),
            "leerlingen": groups["groep_c"],
            "doel": "Meer herhaling, langzamer tempo"
        },
        "groep_d": {
            "naam": "Intensieve Support",
            "aantal": len(groups["groep_d"]),
            "leerlingen": groups["groep_d"],
            "doel": "1-op-1 support, voorkennis versterken"
        }
    }


@router.get("/teacher/student/{student_id}/session-recommendation")
def get_session_recommendation(student_id: int, db: Session = Depends(get_db)):
    """
    KRITIEK: Adaptieve sessie-lengte advies
    Berekent optimale sessie-lengte en frequentie op basis van student profiel
    """
    leerling = db.query(Student).filter(Student.id == student_id).first()
    if not leerling:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get recent learning paths
    recente_leerpaden = db.query(LearningPath).filter(
        LearningPath.leerling_id == student_id,
        LearningPath.laatste_oefening_op >= datetime.now() - timedelta(days=30)
    ).all()
    
    # Calculate average performance
    if recente_leerpaden:
        gemiddelde_snelheid = sum(lp.gemiddelde_snelheid for lp in recente_leerpaden if lp.gemiddelde_snelheid) / len([lp for lp in recente_leerpaden if lp.gemiddelde_snelheid])
        gemiddelde_juistheid = sum(lp.gemiddelde_juistheid for lp in recente_leerpaden if lp.gemiddelde_juistheid) / len([lp for lp in recente_leerpaden if lp.gemiddelde_juistheid])
        
        # Count problematic states
        paars_count = sum(1 for lp in recente_leerpaden if lp.huidige_status == DiagnosticState.PAARS)
        oranje_count = sum(1 for lp in recente_leerpaden if lp.huidige_status == DiagnosticState.ORANJE)
        groen_count = sum(1 for lp in recente_leerpaden if lp.huidige_status == DiagnosticState.GROEN)
    else:
        gemiddelde_snelheid = 5.0
        gemiddelde_juistheid = 0.8
        paars_count = 0
        oranje_count = 0
        groen_count = 0
    
    # Determine profile
    heeft_werkgeheugen_issues = leerling.heeft_werkgeheugen_issues or paars_count > len(recente_leerpaden) * 0.3
    is_sterk = groen_count > len(recente_leerpaden) * 0.7 if recente_leerpaden else False
    is_langzaam = oranje_count > len(recente_leerpaden) * 0.3 if recente_leerpaden else False
    
    # Calculate optimal session
    if heeft_werkgeheugen_issues:
        sessie_lengte_minuten = 3
        sessies_per_week = 6
        reden = "Werkgeheugen-overbelasting gedetecteerd. Korte, frequente sessies werken beter."
    elif is_sterk:
        sessie_lengte_minuten = 10
        sessies_per_week = 2
        reden = "Sterke automatiseerder. Minder oefentijd nodig, al op schema."
    elif is_langzaam:
        sessie_lengte_minuten = 7
        sessies_per_week = 5
        reden = "Langzamer tempo. Meer oefentijd nodig om in te halen."
    else:  # Gemiddeld
        sessie_lengte_minuten = 10
        sessies_per_week = 3
        reden = "Gemiddeld profiel. Normale oefentijd om op schema te blijven."
    
    return {
        "leerling_id": student_id,
        "leerling_naam": leerling.naam,
        "aanbeveling": {
            "sessie_lengte_minuten": sessie_lengte_minuten,
            "sessies_per_week": sessies_per_week,
            "totaal_minuten_per_week": sessie_lengte_minuten * sessies_per_week,
            "reden": reden
        },
        "profiel": {
            "heeft_werkgeheugen_issues": heeft_werkgeheugen_issues,
            "is_sterk": is_sterk,
            "is_langzaam": is_langzaam,
            "gemiddelde_snelheid": round(gemiddelde_snelheid, 2) if recente_leerpaden else None,
            "gemiddelde_juistheid": round(gemiddelde_juistheid * 100, 1) if recente_leerpaden else None
        }
    }


@router.get("/teacher/student/{student_id}/interventions")
def get_suggested_interventions(student_id: int, db: Session = Depends(get_db)):
    """
    Get suggested interventions for a student
    """
    leerling = db.query(Student).filter(Student.id == student_id).first()
    if not leerling:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get recent learning paths with issues
    recente_leerpaden = db.query(LearningPath).filter(
        LearningPath.leerling_id == student_id,
        LearningPath.laatste_oefening_op >= datetime.now() - timedelta(days=14)
    ).all()
    
    suggesties = []
    
    for leerpad in recente_leerpaden:
        status = leerpad.huidige_status
        
        from app.models.exercise import ExerciseTemplate
        template = db.query(ExerciseTemplate).filter(ExerciseTemplate.id == leerpad.oefening_template_id).first()
        template_naam = template.naam if template else "onbekend"
        
        if status == DiagnosticState.PAARS:
            suggesties.append({
                "type": InterventionType.SESSIE_LENGTE_AANPASSEN,
                "beschrijving": f"Werkgeheugen-overbelast bij {template_naam}",
                "reden": "Gaat te snel, maakt veel fouten door cognitieve overbelasting",
                "parameters": {
                    "sessie_lengte_minuten": 5,
                    "frequentie_per_week": 6,
                    "focus": "juistheid_eerst"
                },
                "verwachte_resultaat": "Minder fouten, betere focus"
            })
        elif status == DiagnosticState.GEEL:
            suggesties.append({
                "type": InterventionType.MEER_OEFENTIJD,
                "beschrijving": f"Traag maar juist bij {template_naam}",
                "reden": "Juistheid is goed, maar snelheid moet omhoog",
                "parameters": {
                    "extra_sessies_per_week": 2,
                    "focus": "snelheidsconditionering"
                },
                "verwachte_resultaat": "Snellere reactietijden"
            })
        elif status == DiagnosticState.BLAUW:
            suggesties.append({
                "type": InterventionType.SNEELHEID_TERUGNEMEN,
                "beschrijving": f"Slordig door snelheidsdrift bij {template_naam}",
                "reden": "Gaat te snel, maakt fouten",
                "parameters": {
                    "timer_verbergen": True,
                    "focus": "zorgvuldigheid"
                },
                "verwachte_resultaat": "Betere juistheid"
            })
    
    return {"suggesties": suggesties, "leerling": {"id": leerling.id, "naam": leerling.naam}}


@router.get("/teacher/class/{class_id}/differentiation-groups")
def get_differentiation_groups(class_id: int, db: Session = Depends(get_db)):
    """
    Generate suggested differentiation groups
    """
    klas = db.query(Class).filter(Class.id == class_id).first()
    if not klas:
        raise HTTPException(status_code=404, detail="Class not found")
    
    leerlingen = db.query(Student).filter(
        Student.klas_id == class_id,
        Student.actief == True
    ).all()
    
    # Group students by performance
    groep_a = []  # Strong automatizers
    groep_b = []  # On track
    groep_c = []  # Slower
    groep_d = []  # Very behind
    
    for leerling in leerlingen:
        leerpaden = db.query(LearningPath).filter(
            LearningPath.leerling_id == leerling.id
        ).all()
        
        if not leerpaden:
            groep_d.append(leerling.id)
            continue
        
        geautomatiseerd = sum(1 for lp in leerpaden if lp.is_geautomatiseerd)
        percentage = geautomatiseerd / len(leerpaden) if leerpaden else 0.0
        
        if percentage >= 0.8:
            groep_a.append(leerling.id)
        elif percentage >= 0.5:
            groep_b.append(leerling.id)
        elif percentage >= 0.2:
            groep_c.append(leerling.id)
        else:
            groep_d.append(leerling.id)
    
    return {
        "groep_a": {"aantal": len(groep_a), "leerling_ids": groep_a, "beschrijving": "Sterke automatiseerders"},
        "groep_b": {"aantal": len(groep_b), "leerling_ids": groep_b, "beschrijving": "Op schema"},
        "groep_c": {"aantal": len(groep_c), "leerling_ids": groep_c, "beschrijving": "Langzamer"},
        "groep_d": {"aantal": len(groep_d), "leerling_ids": groep_d, "beschrijving": "Zeer achter"}
    }

